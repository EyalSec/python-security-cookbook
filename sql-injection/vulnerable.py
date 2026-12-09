import sqlite3

def find_user(db: sqlite3.Connection, name: str):
    # VULNERABLE: the value becomes part of the SQL text
    return db.execute(f"SELECT id, name FROM users WHERE name = '{name}'").fetchall()
