import pytest

from app.errors import (InsufficientStockError, NotFoundError, ValidationError)
from app.services import inventory_service, product_service


def test_adding_stock_updates_quantity_and_history(ctx):
    product = product_service.list_products(search="SSD")[0]
    before = product.quantity

    updated = inventory_service.adjust_stock(product.id, "5", "Purchase", user_id=1)

    assert updated.quantity == before + 5
    history = inventory_service.history_for(product.id)
    assert history[0].change == 5
    assert history[0].reason == "Purchase"


def test_removing_more_than_available_is_refused(ctx):
    product = product_service.list_products(search="MN-2002")[0]  # 2 units
    movements_before = len(inventory_service.history_for(product.id))

    with pytest.raises(InsufficientStockError):
        inventory_service.adjust_stock(product.id, "-3", "Sale", user_id=1)

    # quantity untouched and no extra movement row
    assert product_service.get_product(product.id).quantity == 2
    assert len(inventory_service.history_for(product.id)) == movements_before


def test_removing_exactly_the_last_unit_is_allowed(ctx):
    product = product_service.list_products(search="MN-2002")[0]
    updated = inventory_service.adjust_stock(product.id, "-2", "Sale", user_id=1)
    assert updated.quantity == 0


def test_bad_reason_is_rejected_before_touching_the_database(ctx):
    product = product_service.list_products(search="SSD")[0]
    before = product.quantity

    with pytest.raises(ValidationError):
        inventory_service.adjust_stock(product.id, "1", "Whatever", user_id=1)

    assert product_service.get_product(product.id).quantity == before


def test_history_for_unknown_product(ctx):
    with pytest.raises(NotFoundError):
        inventory_service.history_for(9999)
