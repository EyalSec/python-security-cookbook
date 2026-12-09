import sqlite3
import pytest
import vulnerable, fixed

def db():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE users (id INTEGER, name TEXT)")
    c.executemany("INSERT INTO users VALUES (?, ?)", [(1, "alice"), (2, "bob")])
    return c

ATTACK = "x' OR '1'='1"

def test_vulnerable_returns_every_row():
    assert len(vulnerable.find_user(db(), ATTACK)) == 2

def test_fixed_returns_nothing():
    assert fixed.find_user(db(), ATTACK) == []
    assert fixed.find_user(db(), "alice") == [(1, "alice")]

def test_fixed_rejects_unknown_sort_column():
    with pytest.raises(ValueError):
        fixed.list_users(db(), "name; DROP TABLE users")
