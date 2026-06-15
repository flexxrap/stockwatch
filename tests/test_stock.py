from app.services.stock import find_low_stock


def test_find_low_stock_returns_items_at_or_below_threshold():
    items = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10},
        {"sku": "A2", "name": "Gadget", "quantity": 20, "threshold": 10},
        {"sku": "A3", "name": "Gizmo", "quantity": 10, "threshold": 10},
    ]

    result = find_low_stock(items)

    assert [item["sku"] for item in result] == ["A1", "A3"]


def test_find_low_stock_empty_when_all_above_threshold():
    items = [{"sku": "A1", "name": "Widget", "quantity": 50, "threshold": 10}]

    assert find_low_stock(items) == []
