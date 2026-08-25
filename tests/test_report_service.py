from app.services import inventory_service, report_service


def test_summary_matches_the_seed_data(ctx):
    summary = report_service.dashboard_summary()

    assert summary["product_count"] == 7
    assert summary["units_in_stock"] == 105
    assert summary["stock_value"] > 0
    # KB-1002 (3/6), MN-2002 (2/4) and CB-3002 (8/15) are at or below their level
    assert summary["low_stock_count"] == 3


def test_stock_value_by_category_is_sorted_desc(ctx):
    rows = report_service.stock_value_by_category()
    values = [row["value"] for row in rows]

    assert values == sorted(values, reverse=True)
    assert {row["category"] for row in rows} == {
        "Keyboards", "Monitors", "Cables", "Storage"
    }


def test_low_stock_list_reacts_to_a_stock_movement(ctx):
    before = {p.sku for p in report_service.low_stock_products()}
    assert "KB-1002" in before

    product = [p for p in report_service.low_stock_products() if p.sku == "KB-1002"][0]
    inventory_service.adjust_stock(product.id, "50", "Purchase", user_id=1)

    after = {p.sku for p in report_service.low_stock_products()}
    assert "KB-1002" not in after
