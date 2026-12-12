import sqlite3
from datetime import datetime
from config import DB_PATH

sqlite3.connect(DB_PATH)


# database.py
import sqlite3
from datetime import datetime
from pathlib import Path

APP_DIR = Path.home() / "Documents" / "Aplikasi Keuangan"
APP_DIR.mkdir(exist_ok=True)

DB_PATH = APP_DIR / "pengeluaran.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor = conn.cursor()

def init_db():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        code TEXT PRIMARY KEY,
        name TEXT,
        price INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        code TEXT,
        name TEXT,
        price INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)
    # Masukkan nilai default kamera (index 0) jika belum ada
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('last_camera', '0')")

    conn.commit()

def get_last_camera():
    # Menggunakan koneksi yang sudah ada atau buka baru dengan DB_PATH
    temp_conn = sqlite3.connect(DB_PATH)
    temp_cursor = temp_conn.cursor()
    temp_cursor.execute("SELECT value FROM settings WHERE key = 'last_camera'")
    result = temp_cursor.fetchone()
    temp_conn.close()
    return int(result[0]) if result else 0

def update_last_camera(index):
    temp_conn = sqlite3.connect(DB_PATH)
    temp_cursor = temp_conn.cursor()
    temp_cursor.execute("UPDATE settings SET value = ? WHERE key = 'last_camera'", (str(index),))
    temp_conn.commit()
    temp_conn.close()

def add_or_update_product(code, name, price):
    cursor.execute("""
    INSERT OR REPLACE INTO products (code, name, price)
    VALUES (?, ?, ?)
    """, (code, name, price))
    conn.commit()

def get_product(code):
    cursor.execute("SELECT * FROM products WHERE code=?", (code,))
    return cursor.fetchone()

def add_history(code, name, price):
    date = datetime.now().strftime("%d-%m-%Y")
    cursor.execute("""
    INSERT INTO history (date, code, name, price)
    VALUES (?, ?, ?, ?)
    """, (date, code, name, price))
    conn.commit()

def get_history():
    cursor.execute("SELECT * FROM history ORDER BY id ASC")
    return cursor.fetchall()

def get_products():
    cursor.execute("SELECT * FROM products")
    return cursor.fetchall()

def delete_product(code):
    cursor.execute("DELETE FROM products WHERE code=?", (code,))
    conn.commit()

def update_product(code, name, price):
    cursor.execute("""
    UPDATE products SET name=?, price=? WHERE code=?
    """, (name, price, code))
    conn.commit()

def get_history_grouped():
    cursor.execute("""
    SELECT date, code, name, price
    FROM history
    ORDER BY substr(date,7,4), substr(date,4,2), substr(date,1,2)
    """)
    return cursor.fetchall()

def reset_history():
    cursor.execute("DELETE FROM history")
    conn.commit()
