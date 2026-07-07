import os
import sqlite3
from config import Config

os.makedirs(os.path.dirname(Config.DATABASE), exist_ok=True)

def get_connection():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    print("Database path:", Config.DATABASE)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        price TEXT,
        rating TEXT,
        availability TEXT,
        image TEXT
    )
    """)

    conn.commit()
    conn.close()