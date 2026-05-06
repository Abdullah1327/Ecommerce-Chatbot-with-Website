# ⚡ TechNova — E-Commerce Website with AI Chatbot

A premium electronics e-commerce website built with **Flask + SQLite**, featuring an AI-powered chatbot that can answer FAQs, take orders, and track deliveries — all in real-time.

---

## 📸 Features

- **3 Pages** — Home, Shop Now, Categories
- **10 Electronics Products** — stored and served from SQLite
- **AI Chatbot (TechBot)** — powered by Groq (Llama 3.3 70B)
  - 💬 Answer product & store FAQs
  - 🛒 Place orders (saved to DB with a unique Order ID)
  - 📦 Track orders by Order ID
  - 🔍 Searches product database for context-aware answers
- **Premium Dark-Mode UI** — glassmorphism, animations, responsive design

---

## 🗂️ Project Structure

```
Ecommerce agent vibe coding/
├── app.py              ← Flask server (routes + chatbot API)
├── database.py         ← SQLite schema, product seeding, helper functions
├── ecommerce.db        ← SQLite database (auto-created on first run)
├── .env                ← API keys (Groq)
├── requirements.txt    ← Python dependencies
│
├── static/
│   ├── css/
│   │   └── styles.css  ← Dark-mode design system
│   └── js/
│       ├── chatbot.js  ← Chatbot widget logic
│       └── main.js     ← Navbar scroll + animations
│
└── templates/
    ├── index.html      ← Home page
    ├── shop.html       ← Shop Now page (all 10 products)
    └── categories.html ← Categories page
```

---

## ⚙️ Setup & Installation

### 1. Clone / Open the project
```
cd "d:\Ecommerce agent vibe coding"
```

### 2. Activate the virtual environment
```bash
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your Groq API key
Open `.env` and paste your key:
```
GROQ_API_KEY=gsk_your_key_here
```
> Get a free key at [console.groq.com](https://console.groq.com) → API Keys → Create API Key

### 5. Run the server
```bash
python app.py
```

### 6. Open in browser
```
http://127.0.0.1:8080
```

---

## 🗄️ Database

The SQLite database (`ecommerce.db`) is **auto-created** when you first run the app.

### Tables

#### `products`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | TEXT | Product name |
| brand | TEXT | Brand name |
| category | TEXT | Category |
| price | REAL | Price in USD |
| description | TEXT | Product details |
| stock | INTEGER | Units available |
| image | TEXT | Image filename |

#### `orders`
| Column | Type | Description |
|--------|------|-------------|
| id | TEXT | Order ID (e.g. `ORD-ABC123`) |
| customer_name | TEXT | Customer name |
| customer_address | TEXT | Delivery address |
| customer_phone | TEXT | Phone number |
| product_id | INTEGER | FK → products.id |
| product_name | TEXT | Product name snapshot |
| quantity | INTEGER | Units ordered |
| total_price | REAL | Total cost |
| status | TEXT | `Processing` / `Shipped` / `Delivered` |
| created_at | TEXT | Order timestamp |

### View the database
Install the **SQLite Viewer** extension in VS Code and click `ecommerce.db` in the sidebar.

### Update product prices
If you change prices in `database.py`, update the live DB directly:
```bash
venv\Scripts\python -c "from database import get_db; conn=get_db(); conn.execute('UPDATE products SET price=1200.99 WHERE id=1'); conn.commit(); conn.close()"
```

---

## 🤖 Chatbot — TechBot

The floating **💬 button** (bottom-right corner) opens TechBot on every page.

### How to use

| Goal | What to say |
|------|-------------|
| Browse products | *"What laptops do you have?"* |
| Place an order | *"I want to order the Sony headphones"* — bot will ask for your name, address, phone |
| Track an order | *"Track my order ORD-ABC123"* |
| Ask about policies | *"What is your return policy?"* / *"How long does shipping take?"* |

### Order placement flow
1. Tell TechBot which product you want
2. Provide: **name**, **delivery address**, **phone number**
3. Bot confirms and returns an **Order ID** (e.g. `ORD-XK92A1`)
4. Order is saved to the `orders` table in SQLite
5. Use the Order ID anytime to track your order

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page |
| GET | `/shop` | Shop Now page |
| GET | `/categories` | Categories page |
| GET | `/api/products` | JSON list of all products |
| POST | `/api/chat` | Chatbot (send `{message, messages}`) |
| POST | `/api/order` | Place order directly via API |
| GET | `/api/order/<id>` | Track order by ID |

---

## 📦 Products

| # | Product | Category | Price |
|---|---------|----------|-------|
| 1 | Samsung Galaxy S24 Ultra | Smartphones | $1,200.99 |
| 2 | Apple MacBook Pro 14" | Laptops | $1,999.99 |
| 3 | Sony WH-1000XM5 | Audio | $349.99 |
| 4 | Apple Watch Series 9 | Smartwatches | $399.99 |
| 5 | iPad Pro 12.9" | Tablets | $1,099.99 |
| 6 | JBL Charge 5 | Audio | $179.99 |
| 7 | Logitech G502 X Plus | Accessories | $159.99 |
| 8 | Keychron K8 Pro | Accessories | $99.99 |
| 9 | Logitech C920s HD Pro | Accessories | $79.99 |
| 10 | Anker 341 USB-C Hub | Accessories | $29.99 |

---

## 🏪 Store Policies (built into TechBot)

- 🚚 **Free shipping** on orders over $100
- 🔄 **30-day returns** — hassle-free
- 🛡️ **1-year warranty** on all electronics
- 💳 **Payments** — credit/debit cards, PayPal, bank transfer
- 📅 **Delivery** — 3–5 business days (standard) | 1–2 days (express +$15)
- 📧 **Support** — support@technova.com | +1-800-TECH-NOVA

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python + Flask |
| Database | SQLite (via `sqlite3` — no install needed) |
| AI / Chatbot | Groq API (Llama 3.3 70B) |
| Frontend | HTML + Vanilla CSS + JS |
| Env config | python-dotenv |

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| Chatbot says "API Key Error" | Check `.env` has `GROQ_API_KEY=gsk_...` and restart server |
| Old key still loading | `load_dotenv(override=True)` is already set — just restart server |
| Price change in `database.py` not showing | Run UPDATE query directly or delete `ecommerce.db` to re-seed |
| Port already in use | Change `port=8080` to any free port in the last line of `app.py` |
| Product images missing | Images use emoji fallback (📦) — add `.jpg` files to `static/images/products/` |
