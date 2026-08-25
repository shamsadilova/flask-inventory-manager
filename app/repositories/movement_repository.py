from ..db import get_db
from ..models import Movement

BASE_SELECT = """
    SELECT m.*, u.username, p.name AS product_name
    FROM stock_movements m
    LEFT JOIN users u    ON u.id = m.user_id
    LEFT JOIN products p ON p.id = m.product_id
"""


def insert(product_id, user_id, change, reason):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO stock_movements (product_id, user_id, change, reason) VALUES (?, ?, ?, ?)",
        (product_id, user_id, change, reason),
    )
    return cursor.lastrowid


def find_for_product(product_id, limit=25):
    rows = get_db().execute(
        BASE_SELECT + " WHERE m.product_id = ? ORDER BY m.id DESC LIMIT ?",
        (product_id, limit),
    ).fetchall()
    return [Movement.from_row(row) for row in rows]


def find_recent(limit=10):
    rows = get_db().execute(
        BASE_SELECT + " ORDER BY m.id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [Movement.from_row(row) for row in rows]
