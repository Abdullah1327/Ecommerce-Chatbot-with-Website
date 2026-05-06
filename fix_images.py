import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from database import PRODUCTS, DB_PATH

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

for p in PRODUCTS:
    cur.execute("UPDATE products SET image = ? WHERE id = ?", (p['image'], p['id']))
    print(f"  Updated product {p['id']} ({p['name']}): image = {p['image']}")

conn.commit()
conn.close()
print("\nAll image filenames synced to the database successfully!")
