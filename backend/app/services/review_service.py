
import sqlite3
from pathlib import Path

# Store the database inside the project
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = PROJECT_ROOT / "data" / "processed" / "foodsphere.db"


def create_review_table():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                restaurant_name TEXT NOT NULL,
                review_text TEXT NOT NULL,
                sentiment TEXT NOT NULL,
                confidence REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


if __name__ == "__main__":
    create_review_table()
    print(f"Review database created at: {DB_PATH}")



def save_review(
    restaurant_name: str,
    review_text: str,
    sentiment: str,
    confidence: float
):
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            INSERT INTO reviews (
                restaurant_name,
                review_text,
                sentiment,
                confidence
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                restaurant_name,
                review_text,
                sentiment,
                confidence
            )
        )

        return cursor.lastrowid

    
def get_reviews(restaurant_name: str):
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT *
            FROM reviews
            WHERE restaurant_name = ?
            ORDER BY created_at DESC
            """,
            (restaurant_name,)
        ).fetchall()

        return [dict(row) for row in rows]