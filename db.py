import sqlite3
import os
from pathlib import Path
from datetime import datetime

DATA_DIR = Path(os.environ.get("DATA_DIR", "data"))
DB_PATH = DATA_DIR / "affiliate_studio.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, price REAL DEFAULT 0,
            affiliate_url TEXT DEFAULT '', image_path TEXT DEFAULT '',
            notes TEXT DEFAULT '', created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS posts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER, platform TEXT, status TEXT,
            post_url TEXT DEFAULT '', created_at TEXT NOT NULL,
            FOREIGN KEY(product_id) REFERENCES products(id))""")

def add_product(name, price, url, image_path, notes):
    with connect() as con:
        con.execute("INSERT INTO products(name,price,affiliate_url,image_path,notes,created_at) VALUES(?,?,?,?,?,?)",
                    (name, price, url, image_path, notes, datetime.now().isoformat(timespec="seconds")))

def list_products():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM products ORDER BY id DESC")]

def delete_product(product_id):
    with connect() as con:
        con.execute("DELETE FROM products WHERE id=?", (product_id,))

def update_product(product_id, **fields):
    allowed = {"name","price","affiliate_url","image_path","notes"}
    data = {k:v for k,v in fields.items() if k in allowed}
    if not data: return
    clause = ", ".join(f"{k}=?" for k in data)
    with connect() as con:
        con.execute(f"UPDATE products SET {clause} WHERE id=?", (*data.values(), product_id))

def add_post(product_id, platform, status, post_url):
    with connect() as con:
        con.execute("INSERT INTO posts(product_id,platform,status,post_url,created_at) VALUES(?,?,?,?,?)",
                    (product_id, platform, status, post_url, datetime.now().isoformat(timespec="seconds")))

def list_posts():
    with connect() as con:
        rows = con.execute("""SELECT posts.*, products.name AS product_name
            FROM posts LEFT JOIN products ON products.id=posts.product_id
            ORDER BY posts.id DESC""")
        return [dict(r) for r in rows]
