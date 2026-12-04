import sqlite3

DATABASE_NAME = "exepenses.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn



def init_db():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                description TEXT
            )
        """)

        # Check whether the description column exists
        cursor.execute("PRAGMA table_info(expenses)")
        columns = [row["name"] for row in cursor.fetchall()]

        # Add the column if it is missing
        if "description" not in columns:
            cursor.execute(
                "ALTER TABLE expenses ADD COLUMN description TEXT"
            )

        conn.commit()

    finally:
        conn.close()
