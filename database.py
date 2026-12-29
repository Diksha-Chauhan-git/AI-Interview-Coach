import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("interviews.db")

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                answers TEXT NOT NULL
            )
        """)

def save_report(category, score, answers):
    import json
    with connect() as conn:
        conn.execute(
            "INSERT INTO reports(category, score, answers) VALUES (?, ?, ?)",
            (category, score, json.dumps(answers))
        )

def get_reports():
    with connect() as conn:
        return conn.execute(
            "SELECT id, created_at, category, score FROM reports ORDER BY id DESC"
        ).fetchall()
