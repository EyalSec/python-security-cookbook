# SQL injection in Python

**How do I prevent SQL injection in Python?** Pass values as query parameters (`cursor.execute("... WHERE name = ?", (name,))`), never by formatting them into the SQL string. Identifiers (table or column names) cannot be parameters, so map them through an allow-list.

## Vulnerable

```python
import sqlite3

def find_user(db: sqlite3.Connection, name: str):
    # VULNERABLE: the value becomes part of the SQL text
    return db.execute(f"SELECT id, name FROM users WHERE name = '{name}'").fetchall()
```

## Fixed

```python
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
```

`test_sql_injection.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest sql-injection
```

## Catching it at runtime

es-python checks the statement text each driver really sends (sqlite3, psycopg2, psycopg 3, mysqlclient, SQLAlchemy `text()`, Django `raw()`), so the vulnerable version is reported with the request value and the line, and a parameterized query never fires. More: [SQL injection in Python](https://eyalsec.com/docs/python-sql-injection).
