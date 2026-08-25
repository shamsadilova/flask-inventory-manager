import pytest

from app.errors import DuplicateError, NotFoundError, ValidationError
from app.services import product_service


def test_create_then_read_back(ctx, product_payload):
    product_id = product_service.create_product(product_payload)
    product = product_service.get_product(product_id)

    assert product.sku == "TS-9001"
    assert product.unit_price == 19.99
    assert product.quantity == 10
    assert product.category_name == "Keyboards"
    assert product.stock_value == 199.9


def test_duplicate_sku_is_refused(ctx, product_payload):
    product_payload["sku"] = "KB-1001"  # already in the seed data
    with pytest.raises(DuplicateError):
        product_service.create_product(product_payload)


def test_invalid_price_does_not_create_anything(ctx, product_payload):
    before = len(product_service.list_products())
    product_payload["unit_price"] = "free"

    with pytest.raises(ValidationError):
        product_service.create_product(product_payload)

    assert len(product_service.list_products()) == before


def test_search_matches_name_or_sku(ctx):
    by_name = product_service.list_products(search="Monitor")
    by_sku = product_service.list_products(search="CB-30")

    assert len(by_name) == 2
    assert {p.sku for p in by_sku} == {"CB-3001", "CB-3002"}


def test_low_stock_filter_uses_each_product_reorder_level(ctx):
    low = product_service.list_products(only_low_stock=True)
    skus = {p.sku for p in low}

    assert "KB-1002" in skus   # 3 units, reorder level 6
    assert "CB-3002" in skus   # 8 units, reorder level 15
    assert "CB-3001" not in skus  # 60 units, reorder level 20


def test_update_keeps_quantity_untouched(ctx, product_payload):
    product_id = product_service.create_product(product_payload)
    product_payload["name"] = "Renamed widget"
    product_payload["quantity"] = "999"  # should be ignored by update

    updated = product_service.update_product(product_id, product_payload)

    assert updated.name == "Renamed widget"
    assert updated.quantity == 10


def test_update_to_a_taken_sku_fails(ctx, product_payload):
    product_id = product_service.create_product(product_payload)
    product_payload["sku"] = "MN-2001"

    with pytest.raises(DuplicateError):
        product_service.update_product(product_id, product_payload)


def test_delete_unknown_id(ctx):
    with pytest.raises(NotFoundError):
        product_service.delete_product(4242)
