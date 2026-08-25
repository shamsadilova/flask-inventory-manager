"""Business rules for products.

The blueprints only call functions from this module - they never build SQL
themselves. That made the tests much easier to write because I can call
create_product() directly without going through a request.
"""

import sqlite3

from .. import validators
from ..errors import DuplicateError, NotFoundError
from ..repositories import product_repository as repo


def list_products(search=None, category_id=None, only_low_stock=False, sort="name"):
    return repo.find_all(
        search=search,
        category_id=category_id,
        only_low_stock=only_low_stock,
        sort=sort,
    )


def get_product(product_id):
    product = repo.find_by_id(product_id)
    if product is None:
        raise NotFoundError(f"Product {product_id} does not exist.")
    return product


def _clean(form, require_quantity):
    data = {
        "sku": validators.validate_sku(form.get("sku")),
        "name": validators.required_text(form.get("name"), "Name"),
        "description": validators.optional_text(form.get("description"), "Description"),
        "unit_price": validators.validate_price(form.get("unit_price")),
        "reorder_level": validators.validate_int(
            form.get("reorder_level") or 0, "Reorder level"
        ),
        "category_id": validators.optional_id(form.get("category_id"), "Category"),
        "supplier_id": validators.optional_id(form.get("supplier_id"), "Supplier"),
    }
    if require_quantity:
        data["quantity"] = validators.validate_int(
            form.get("quantity") or 0, "Quantity"
        )
    return data


def create_product(form):
    data = _clean(form, require_quantity=True)
    if repo.find_by_sku(data["sku"]) is not None:
        raise DuplicateError(f"SKU {data['sku']} is already used by another product.")
    try:
        return repo.insert(data)
    except sqlite3.IntegrityError as exc:
        # Race between the check above and the insert, or a CHECK constraint.
        raise DuplicateError(f"Could not save the product: {exc}")


def update_product(product_id, form):
    product = get_product(product_id)
    data = _clean(form, require_quantity=False)

    existing = repo.find_by_sku(data["sku"])
    if existing is not None and existing.id != product.id:
        raise DuplicateError(f"SKU {data['sku']} is already used by another product.")

    repo.update(product_id, data)
    return get_product(product_id)


def delete_product(product_id):
    deleted = repo.delete(product_id)
    if not deleted:
        raise NotFoundError(f"Product {product_id} does not exist.")


def categories():
    return repo.all_categories()


def suppliers():
    return repo.all_suppliers()
