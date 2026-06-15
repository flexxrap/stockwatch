from app.services.report import format_report


def test_format_report_all_ok():
    assert format_report(0, []) == "✅ All stock levels are OK."


def test_format_report_low_stock():
    purchase_order = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10, "order_quantity": 15},
    ]

    report = format_report(1, purchase_order)

    assert "1 item(s) low on stock" in report
    assert "Widget" in report
    assert "A1" in report
    assert "order 15" in report
