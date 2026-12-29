import os
import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/lab.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                item TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

        existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing == 0:
            users = [
                ("alice", generate_password_hash("AliceLab!23"), "student"),
                ("bob", generate_password_hash("BobLab!23"), "student"),
                ("admin", generate_password_hash("AdminLab!23"), "staff"),
            ]
            conn.executemany(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                users,
            )
            alice_id = conn.execute("SELECT id FROM users WHERE username = 'alice'").fetchone()[0]
            bob_id = conn.execute("SELECT id FROM users WHERE username = 'bob'").fetchone()[0]

            invoices = [
                (alice_id, "Python Analytics Cohort", 250.00, "Paid"),
                (alice_id, "SQL Mastery Workshop", 120.00, "Pending"),
                (bob_id, "Machine Learning Bootcamp", 350.00, "Paid"),
            ]
            conn.executemany(
                "INSERT INTO invoices (user_id, item, amount, status) VALUES (?, ?, ?, ?)",
                invoices,
            )
            conn.commit()