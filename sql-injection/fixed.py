import sqlite3

SORTABLE = {"id", "name"}

def find_user(db: sqlite3.Connection, name: str):
    # FIXED: the value is a bound parameter; the SQL text never changes
    return db.execute("SELECT id, name FROM users WHERE name = ?", (name,)).fetchall()

def list_users(db: sqlite3.Connection, order_by: str):
    # identifiers cannot be parameters: allow-list them
    if order_by not in SORTABLE:
        raise ValueError("bad sort column")
    return db.execute(f"SELECT id, name FROM users ORDER BY {order_by}").fetchall()
