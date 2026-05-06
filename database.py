import sqlite3
import os
import random
import string
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'ecommerce.db')

PRODUCTS = [
    {
        "id": 1,
        "name": "Samsung Galaxy S24 Ultra",
        "brand": "Samsung",
        "category": "Smartphones",
        "price": 1200.99,
        "description": "6.8-inch Dynamic AMOLED display, 200MP camera, Snapdragon 8 Gen 3, 5000mAh battery, built-in S Pen.",
        "stock": 25,
        "image": "samsung-s24.jpg"
    },
    {
        "id": 2,
        "name": "Apple MacBook Pro 14\"",
        "brand": "Apple",
        "category": "Laptops",
        "price": 1999.99,
        "description": "Apple M3 Pro chip, 14-inch Liquid Retina XDR display, 18GB RAM, 512GB SSD, up to 18 hours battery.",
        "stock": 15,
        "image": "apple-mac-pro-14.jpg"
    },
    {
        "id": 3,
        "name": "Sony WH-1000XM5",
        "brand": "Sony",
        "category": "Audio",
        "price": 349.99,
        "description": "Industry-leading noise cancelling, 30-hour battery, multipoint connection, premium sound quality.",
        "stock": 40,
        "image": "sony-Wh.jpg"
    },
    {
        "id": 4,
        "name": "Apple Watch Series 9",
        "brand": "Apple",
        "category": "Smartwatches",
        "price": 399.99,
        "description": "S9 SiP chip, Double Tap gesture, 18-hour battery, blood oxygen monitoring, ECG app, GPS.",
        "stock": 30,
        "image": "apple-watch-series-9.jpg"
    },
    {
        "id": 5,
        "name": "iPad Pro 12.9\"",
        "brand": "Apple",
        "category": "Tablets",
        "price": 1099.99,
        "description": "M2 chip, 12.9-inch Liquid Retina XDR, Apple Pencil support, 5G connectivity, USB-C Thunderbolt.",
        "stock": 20,
        "image": "apple-ipad-pro.jpg"
    },
    {
        "id": 6,
        "name": "JBL Charge 5",
        "brand": "JBL",
        "category": "Audio",
        "price": 179.99,
        "description": "Portable Bluetooth speaker, 20-hour playtime, IP67 waterproof, built-in power bank, bold JBL Pro Sound.",
        "stock": 50,
        "image": "speaker-jbl-charge-5.jpg"
    },
    {
        "id": 7,
        "name": "Logitech G502 X Plus",
        "brand": "Logitech",
        "category": "Accessories",
        "price": 159.99,
        "description": "Wireless gaming mouse, HERO 25K sensor, 89-hour battery, LIGHTFORCE hybrid switches, 13 programmable buttons.",
        "stock": 35,
        "image": "logitech-G502-mouse.jpg"
    },
    {
        "id": 8,
        "name": "Keychron K8 Pro",
        "brand": "Keychron",
        "category": "Accessories",
        "price": 99.99,
        "description": "Tenkeyless wireless mechanical keyboard, hot-swappable, RGB backlight, compatible with Mac/Windows, Gateron switches.",
        "stock": 45,
        "image": "keyboard-k8-pro.jpg"
    },
    {
        "id": 9,
        "name": "Logitech C920s HD Pro",
        "brand": "Logitech",
        "category": "Accessories",
        "price": 79.99,
        "description": "1080p/30fps HD webcam with privacy shutter, stereo audio, autofocus, works with Zoom and Teams.",
        "stock": 60,
        "image": "logitech-webcam.jpg"
    },
    {
        "id": 10,
        "name": "Anker 341 USB-C Hub",
        "brand": "Anker",
        "category": "Accessories",
        "price": 29.99,
        "description": "7-in-1 USB-C hub, 4K HDMI, 100W Power Delivery, SD/microSD card reader, 3 USB-A ports.",
        "stock": 80,
        "image": "Anker-usb.jpg"
    }
    
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Products table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            stock INTEGER DEFAULT 0,
            image TEXT
        )
    ''')

    # Orders table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL,
            customer_address TEXT NOT NULL,
            customer_phone TEXT,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER DEFAULT 1,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'Processing',
            created_at TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')

    conn.commit()

    # Seed products if empty
    cur.execute('SELECT COUNT(*) FROM products')
    if cur.fetchone()[0] == 0:
        for p in PRODUCTS:
            cur.execute('''
                INSERT INTO products (id, name, brand, category, price, description, stock, image)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (p['id'], p['name'], p['brand'], p['category'],
                  p['price'], p['description'], p['stock'], p['image']))
        conn.commit()

    conn.close()


def get_all_products():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM products')
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_products(query):
    conn = get_db()
    cur = conn.cursor()
    q = f'%{query}%'
    cur.execute('''
        SELECT * FROM products
        WHERE name LIKE ? OR brand LIKE ? OR category LIKE ? OR description LIKE ?
    ''', (q, q, q, q))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product_by_id(product_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def generate_order_id():
    chars = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choices(chars, k=6))
    return f'ORD-{suffix}'


def create_order(customer_name, customer_address, customer_phone, product_id, quantity=1):
    product = get_product_by_id(product_id)
    if not product:
        return None, "Product not found"
    if product['stock'] < quantity:
        return None, f"Only {product['stock']} units in stock"

    order_id = generate_order_id()
    total_price = product['price'] * quantity
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO orders (id, customer_name, customer_address, customer_phone,
                            product_id, product_name, quantity, total_price, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (order_id, customer_name, customer_address, customer_phone,
          product_id, product['name'], quantity, total_price, 'Processing', created_at))

    # Reduce stock
    cur.execute('UPDATE products SET stock = stock - ? WHERE id = ?', (quantity, product_id))
    conn.commit()
    conn.close()

    return {
        'order_id': order_id,
        'product_name': product['name'],
        'quantity': quantity,
        'total_price': total_price,
        'status': 'Processing',
        'created_at': created_at
    }, None


def get_order(order_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM orders WHERE id = ?', (order_id.upper(),))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_categories():
    products = get_all_products()
    cats = {}
    for p in products:
        cat = p['category']
        if cat not in cats:
            cats[cat] = {'name': cat, 'count': 0, 'products': []}
        cats[cat]['count'] += 1
        cats[cat]['products'].append(p)
    return list(cats.values())

   

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully!")
