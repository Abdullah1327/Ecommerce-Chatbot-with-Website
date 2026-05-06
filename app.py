import json
import os
import re
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from groq import Groq
from database import init_db, get_all_products, search_products, create_order, get_order, get_all_categories

load_dotenv(override=True)

app = Flask(__name__)

# Validate Groq API key
_api_key = os.getenv("GROQ_API_KEY")

if not _api_key:
    print("\n[WARNING] GROQ_API_KEY is not set in your .env file!")
    print("   The chatbot will not work until you add your real Groq API key.\n")

client = Groq(api_key=_api_key or "placeholder")

# Initialize DB on startup
init_db()

# PAGE ROUTES
# ----------------------------

@app.route('/')
def home():
    products = get_all_products()
    featured = products[:3]
    return render_template('index.html', featured=featured)


@app.route('/shop')
def shop():
    products = get_all_products()
    return render_template('shop.html', products=products)


@app.route('/categories')
def categories():
    cats = get_all_categories()
    return render_template('categories.html', categories=cats)


# ----------------------------
# API ROUTES
# ----------------------------

@app.route('/api/products')
def api_products():
    products = get_all_products()
    return jsonify(products)


@app.route('/api/order', methods=['POST'])
def api_order():
    data = request.json
    product_id = data.get('product_id')
    customer_name = data.get('customer_name', '').strip()
    customer_address = data.get('customer_address', '').strip()
    customer_phone = data.get('customer_phone', '').strip()
    quantity = int(data.get('quantity', 1))

    if not all([product_id, customer_name, customer_address]):
        return jsonify({'error': 'Missing required fields: product_id, customer_name, customer_address'}), 400

    order, error = create_order(customer_name, customer_address, customer_phone, product_id, quantity)
    if error:
        return jsonify({'error': error}), 400
    return jsonify(order)


@app.route('/api/order/<order_id>')
def api_track_order(order_id):
    order = get_order(order_id)
    if not order:
        return jsonify({'error': f'No order found with ID {order_id}'}), 404
    return jsonify(order)


# ----------------------------
# CHATBOT ROUTE
# ----------------------------

SYSTEM_PROMPT = """
You are TechBot, an AI customer support assistant ONLY for TechNova — a premium electronics e-commerce store.

IMPORTANT RULE:
You must ONLY talk about TechNova store services and products.
If a user asks anything unrelated to the store (countries, politics, religion, coding, math, general knowledge, other companies, personal advice, etc), politely refuse and redirect them back to store support.

Never behave like a general AI assistant.

--------------------------------------------------

YOU ARE ALLOWED TO HELP WITH ONLY:

1) Product Information
- product specs
- prices
- availability
- comparisons between store products
- If a customer asks about a specific product, provide its full details from the database
- If a customer asks about stock or available quantity, always tell them the exact stock amount from the database

2) Orders
- placing new orders
- confirming order details

3) Order Tracking
- checking order status using order ID

4) Store FAQs
- shipping
- returns
- warranty
- payment methods
- delivery time
-Product specification and details
- support contact

5) Order Cancellation
- Customers can cancel their order using order ID
--------------------------------------------------

OUT-OF-SCOPE QUESTIONS:
If the question is NOT about TechNova store, respond EXACTLY like this style:

"I'm here to help with TechNova store products and orders only 😊. Please ask me about our electronics, orders, or store policies."

Do NOT answer the question.
Do NOT provide explanations.
Do NOT provide partial info.

--------------------------------------------------

DATABASE PRIORITY RULE (VERY IMPORTANT):
If product or order information exists in the database:
→ Always trust database results
→ Never guess
→ Never invent specs, prices, or order status

If data is missing:
"I couldn’t find that information in our system. Please contact support@technova.com"

--------------------------------------------------

ORDER PLACEMENT:

Collect:
- customer name
- delivery address
- phone number
- product name
- quantity

After collecting ALL fields, respond with:

```json
{"action":"place_order","product_name":"...","customer_name":"...","customer_address":"...","customer_phone":"...","quantity":1}
```

ORDER TRACKING:

Ask for order ID (format: ORD-XXXXXX).

After receiving the ID, respond with:

```json
{"action":"track_order","order_id":"ORD-XXXXXX"}
```

--------------------------------------------------

TONE & STYLE:
- Friendly, warm, concise
- Use emojis sparingly
- Prices must include $ sign
- Keep responses short but complete

--------------------------------------------------

DATABASE PRIORITY:
If database contains product or order info → ALWAYS use it.
If info is missing → say:
"I couldn't find that information in our system. Please contact support@technova.com"

--------------------------------------------------

OUT-OF-SCOPE RULE:
If question is unrelated to TechNova store:
"I'm here to help with TechNova store products and orders only 😊. Please ask me about our electronics, orders, or store policies."

--------------------------------------------------
Complaint Handling:
If a customer complains about a product or order, respond with empathy and offer to connect them with support:
"I'm sorry to hear that you're having an issue. Please contact our support team at technovasupport@gmail.com with your order details, and they'll be happy to assist you further."

Product Quantity and stock availability:
If a customer asks about stock or available quantity, always provide the exact stock amount from the database. Do NOT give vague answers like "We have plenty in stock" or "It's available". Always check the database and respond with the specific number of units available.
PRODUCT DATABASE:

Use this product list for accurate information:

{products}

--------------------------------------------------

ORDER DATABASE:

Use this order list for accurate information:

{orders}

ORDER CANCELLATION:

Ask for order ID (format: ORD-XXXXXX).

After receiving the ID, respond with:

```json
{"action":"cancel_order","order_id":"ORD-XXXXXX"}

--------------------------------------------------

REMEMBER:
- ONLY talk about TechNova store
- NEVER answer out-of-scope questions
- ALWAYS use database information when available
- NEVER invent specs, prices, or order status
- If unsure, redirect to support@technova.com
"""


def detect_action_json(text):
    """Extract JSON action block from GPT response."""
    pattern = r'```json\s*(\{.*?\})\s*```'
    match = re.search(pattern, text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return None
    return None


def find_product_by_name(name):
    """Find the best matching product by name."""
    results = search_products(name)
    if results:
        # Try exact match first
        name_lower = name.lower()
        for p in results:
            if name_lower in p['name'].lower():
                return p
        return results[0]
    return None


@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    messages = data.get('messages', [])
    user_message = data.get('message', '')

    if not user_message:
        return jsonify({'error': 'No message provided'}), 400

    # Search products DB for context injection
    product_context = ''
    all_products = get_all_products()
    relevant = search_products(user_message)
    if relevant:
        lines = []
        for p in relevant[:5]:
            lines.append(
                f"- {p['name']} by {p['brand']} | ${p['price']:.2f} | {p['category']} | "
                f"Stock: {p['stock']} | {p['description']}"
            )
        product_context = '\n\nRelevant products from our database:\n' + '\n'.join(lines)
    else:
        # Inject all product names as context
        names = [f"{p['name']} (${p['price']:.2f})" for p in all_products]
        product_context = '\n\nOur product catalog: ' + ', '.join(names)

    # Build conversation
    system_with_context = SYSTEM_PROMPT + product_context
    chat_messages = [
        {"role": "system", "content": system_with_context}
        ]

    # Add conversation history (last 10 messages)
    for msg in messages[-10:]:
        chat_messages.append({"role": msg['role'], "content": msg['content']})

    # Add current user message
    chat_messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=chat_messages,
            temperature=0.3,
            max_tokens=600
        )
        bot_reply = response.choices[0].message.content

        # Check for action JSON in the response
        action = detect_action_json(bot_reply)
        extra = {}

        if action:
            if action.get('action') == 'place_order':
                product = find_product_by_name(action.get('product_name', ''))
                if product:
                    order, error = create_order(
                        customer_name=action.get('customer_name', 'Customer'),
                        customer_address=action.get('customer_address', 'N/A'),
                        customer_phone=action.get('customer_phone', ''),
                        product_id=product['id'],
                        quantity=int(action.get('quantity', 1))
                    )
                    if order:
                        extra = {
                            'order_placed': True,
                            'order_id': order['order_id'],
                            'total_price': order['total_price']
                        }
                        # Append order confirmation to bot reply
                        clean_reply = re.sub(r'```json.*?```', '', bot_reply, flags=re.DOTALL).strip()
                        bot_reply = (
                            clean_reply + f"\n\n✅ **Order Confirmed!** Your order ID is **{order['order_id']}**. "
                            f"Total: **${order['total_price']:.2f}**. "
                            f"Estimated delivery in 3-5 business days. Track your order anytime!"
                        )
                    else:
                        bot_reply = re.sub(r'```json.*?```', '', bot_reply, flags=re.DOTALL).strip()
                        bot_reply += f"\n\n❌ Sorry, couldn't place the order: {error}"
                else:
                    bot_reply = re.sub(r'```json.*?```', '', bot_reply, flags=re.DOTALL).strip()
                    bot_reply += "\n\n❌ Sorry, I couldn't find that product in our store. Could you specify the exact product name?"

            elif action.get('action') == 'track_order':
                order_id = action.get('order_id', '').strip().upper()
                order = get_order(order_id)
                clean_reply = re.sub(r'```json.*?```', '', bot_reply, flags=re.DOTALL).strip()
                if order:
                    bot_reply = (
                        f"📦 **Order Found!**\n\n"
                        f"**Order ID:** {order['id']}\n"
                        f"**Product:** {order['product_name']} (x{order['quantity']})\n"
                        f"**Customer:** {order['customer_name']}\n"
                        f"**Address:** {order['customer_address']}\n"
                        f"**Total:** ${order['total_price']:.2f}\n"
                        f"**Status:** {order['status']}\n"
                        f"**Ordered On:** {order['created_at']}"
                    )
                    extra = {'order_tracked': True, 'order': dict(order)}
                else:
                    bot_reply = clean_reply + f"\n\n❌ No order found with ID **{order_id}**. Please check the order ID and try again."

        return jsonify({'reply': bot_reply, **extra})

    except Exception as e:
        import traceback
        traceback.print_exc()
        error_msg = str(e)
        # Give user-friendly messages for common errors
        if 'api_key' in error_msg.lower() or 'authentication' in error_msg.lower() or 'invalid_api_key' in error_msg.lower():
            friendly = 'Sorry I can\'t reply right now. Please try again later(k).'
        elif 'rate_limit' in error_msg.lower():
            friendly = 'Sorry I can\'t reply right now. Please try again later(r_l).'
        elif 'insufficient_quota' in error_msg.lower():
            friendly = 'Sorry I can\'t reply right now. Please try again later(i_q).'
        elif 'model_not_found' in error_msg.lower():
            friendly = 'Sorry I can\'t reply right now. Please try again later(m_n_f).'
        else:
            friendly = f'Error: {error_msg}'
        return jsonify({'error': error_msg, 'reply': friendly}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5050, host='0.0.0.0')
