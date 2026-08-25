"""Read-only aggregate queries used by the dashboard.

These are plain SQL on purpose: doing the SUM/GROUP BY in Python would mean
loading every product row for nothing.
"""

from ..db import get_db
from ..models import Product


def dashboard_summary():
    db = get_db()
    totals = db.execute(
        """
        SELECT COUNT(*)                        AS product_count,
               COALESCE(SUM(quantity), 0)      AS units_in_stock,
               COALESCE(SUM(quantity * unit_price), 0) AS stock_value
        FROM products
        """
    ).fetchone()

    low_stock_count = db.execute(
        "SELECT COUNT(*) AS n FROM products WHERE quantity <= reorder_level"
    ).fetchone()["n"]

    return {
        "product_count": totals["product_count"],
        "units_in_stock": totals["units_in_stock"],
        "stock_value": round(totals["stock_value"], 2),
        "low_stock_count": low_stock_count,
    }


def stock_value_by_category():
    rows = get_db().execute(
        """
        SELECT COALESCE(c.name, 'Uncategorised') AS category,
               COUNT(p.id)                       AS products,
               COALESCE(SUM(p.quantity), 0)      AS units,
               ROUND(COALESCE(SUM(p.quantity * p.unit_price), 0), 2) AS value
        FROM products p
        LEFT JOIN categories c ON c.id = p.category_id
        GROUP BY c.name
        ORDER BY value DESC
        """
    ).fetchall()
    return [dict(row) for row in rows]


def low_stock_products(limit=10):
    rows = get_db().execute(
        """
        SELECT p.*, c.name AS category_name, s.name AS supplier_name
        FROM products p
        LEFT JOIN categories c ON c.id = p.category_id
        LEFT JOIN suppliers  s ON s.id = p.supplier_id
        WHERE p.quantity <= p.reorder_level
        ORDER BY (p.reorder_level - p.quantity) DESC, p.name
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    return [Product.from_row(row) for row in rows]
