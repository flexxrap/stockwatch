from app.services.purchase_order import generate_purchase_order


def test_generate_purchase_order():
    low_stock_items = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10},
        {"sku": "B1", "name": "Bolt", "quantity": 2, "threshold": 15},
    ]

    order = generate_purchase_order(low_stock_items)

    assert order == [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10, "order_quantity": 15},
        {"sku": "B1", "name": "Bolt", "quantity": 2, "threshold": 15, "order_quantity": 28},
    ]


def test_generate_purchase_order_empty():
    assert generate_purchase_order([]) == []
