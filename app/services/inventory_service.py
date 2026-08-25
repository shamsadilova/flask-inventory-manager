"""Stock movements.

Rule: the products.quantity column is never edited by hand from a form. It only
changes here, and every change also writes a row in stock_movements so the
history stays truthful.
"""

from .. import validators
from ..db import get_db
from ..errors import InsufficientStockError
from ..repositories import movement_repository, product_repository
from .product_service import get_product


def adjust_stock(product_id, change, reason, user_id=None):
    product = get_product(product_id)
    change = validators.validate_change(change)
    reason = validators.validate_reason(reason)

    new_quantity = product.quantity + change
    if new_quantity < 0:
        raise InsufficientStockError(
            f"Only {product.quantity} units of {product.sku} in stock, "
            f"cannot remove {abs(change)}."
        )

    db = get_db()
    try:
        product_repository.update_quantity(product_id, new_quantity)
        movement_repository.insert(product_id, user_id, change, reason)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return get_product(product_id)


def history_for(product_id, limit=25):
    get_product(product_id)  # raises if the id is unknown
    return movement_repository.find_for_product(product_id, limit=limit)


def recent_activity(limit=10):
    return movement_repository.find_recent(limit=limit)
