"""All SQL that touches products lives here.

Everything is parameterised - no f-strings inside the SQL text - because the
search box goes straight into a WHERE clause.
"""

from ..db import get_db
from ..models import Product

BASE_SELECT = """
    SELECT p.*, c.name AS category_name, s.name AS supplier_name
    FROM products p
    LEFT JOIN categories c ON c.id = p.category_id
    LEFT JOIN suppliers  s ON s.id = p.supplier_id
"""


def find_all(search=None, category_id=None, only_low_stock=False, sort="name"):
    sql = BASE_SELECT
    where = []
    params = []

    if search:
        where.append("(p.name LIKE ? OR p.sku LIKE ?)")
        like = f"%{search}%"
        params.extend([like, like])
    if category_id:
        where.append("p.category_id = ?")
        params.append(category_id)
    if only_low_stock:
        where.append("p.quantity <= p.reorder_level")

    if where:
        sql += " WHERE " + " AND ".join(where)

    # whitelist instead of interpolating whatever arrives in the query string
    order_by = {
        "name": "p.name COLLATE NOCASE ASC",
        "quantity": "p.quantity ASC",
        "price": "p.unit_price DESC",
        "newest": "p.id DESC",
    }.get(sort, "p.name COLLATE NOCASE ASC")
    sql += f" ORDER BY {order_by}"

    rows = get_db().execute(sql, params).fetchall()
    return [Product.from_row(row) for row in rows]


def find_by_id(product_id):
    row = get_db().execute(BASE_SELECT + " WHERE p.id = ?", (product_id,)).fetchone()
    return Product.from_row(row) if row else None


def find_by_sku(sku):
    row = get_db().execute(BASE_SELECT + " WHERE p.sku = ?", (sku,)).fetchone()
    return Product.from_row(row) if row else None


def insert(data):
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO products
            (sku, name, description, unit_price, quantity, reorder_level,
             category_id, supplier_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["sku"],
            data["name"],
            data["description"],
            data["unit_price"],
            data["quantity"],
            data["reorder_level"],
            data["category_id"],
            data["supplier_id"],
        ),
    )
    db.commit()
    return cursor.lastrowid


def update(product_id, data):
    db = get_db()
    db.execute(
        """
        UPDATE products
           SET sku = ?, name = ?, description = ?, unit_price = ?,
               reorder_level = ?, category_id = ?, supplier_id = ?,
               updated_at = datetime('now')
         WHERE id = ?
        """,
        (
            data["sku"],
            data["name"],
            data["description"],
            data["unit_price"],
            data["reorder_level"],
            data["category_id"],
            data["supplier_id"],
            product_id,
        ),
    )
    db.commit()


def update_quantity(product_id, new_quantity):
    db = get_db()
    db.execute(
        "UPDATE products SET quantity = ?, updated_at = datetime('now') WHERE id = ?",
        (new_quantity, product_id),
    )
    # caller commits together with the movement row


def delete(product_id):
    db = get_db()
    cursor = db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    db.commit()
    return cursor.rowcount


def all_categories():
    return get_db().execute("SELECT * FROM categories ORDER BY name").fetchall()


def all_suppliers():
    return get_db().execute("SELECT * FROM suppliers ORDER BY name").fetchall()
