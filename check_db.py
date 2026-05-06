import sqlite3
import os
import sys

DB = os.path.join(os.path.dirname(__file__), 'ecommerce.db')
print('DB_PATH=' + DB)
try:
    conn = sqlite3.connect(DB, timeout=5)
    cur = conn.cursor()
    cur.execute('SELECT count(*) FROM products')
    cnt = cur.fetchone()[0]
    print('CONNECTED products_count=' + str(cnt))
    cur.execute('PRAGMA journal_mode')
    jm = cur.fetchone()[0]
    print('journal_mode=' + str(jm))
    conn.close()
except Exception as e:
    print('ERROR:' + str(e))
    sys.exit(1)
