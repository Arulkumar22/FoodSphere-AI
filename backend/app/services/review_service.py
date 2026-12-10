import sqlite3
from pathlib import Path
PROJECT_ROOT=Path(__file__).resolve().parents[3]
DB_PATH=PROJECT_ROOT/"data"/"processed"/"foodsphere.db"
def _connect():
    DB_PATH.parent.mkdir(parents=True,exist_ok=True)
    return sqlite3.connect(DB_PATH)
def create_review_table():
    with _connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT, restaurant_name TEXT NOT NULL,
        review_text TEXT NOT NULL, sentiment TEXT NOT NULL, confidence REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
def save_review(restaurant_name,review_text,sentiment,confidence):
    create_review_table()
    with _connect() as con:
        cur=con.execute("INSERT INTO reviews (restaurant_name,review_text,sentiment,confidence) VALUES (?,?,?,?)",
            (restaurant_name,review_text,sentiment,confidence))
        return cur.lastrowid
def get_reviews(restaurant_name):
    create_review_table()
    with _connect() as con:
        con.row_factory=sqlite3.Row
        rows=con.execute("SELECT * FROM reviews WHERE restaurant_name=? ORDER BY created_at DESC",(restaurant_name,)).fetchall()
        return [dict(row) for row in rows]
