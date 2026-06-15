from unittest.mock import MagicMock, patch


async def test_run_check_creates_purchase_order(client):
    mock_source = MagicMock()
    mock_source.get_items.return_value = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10},
        {"sku": "A2", "name": "Gadget", "quantity": 20, "threshold": 10},
    ]

    with patch("app.api.stockwatch.get_data_source", return_value=mock_source):
        resp = await client.post("/stockwatch/check")

    assert resp.status_code == 201
    body = resp.json()
    assert body["low_stock_count"] == 1
    assert body["purchase_order"] == [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10, "order_quantity": 15}
    ]
    assert "id" in body


async def test_run_check_no_low_stock(client):
    mock_source = MagicMock()
    mock_source.get_items.return_value = [
        {"sku": "A2", "name": "Gadget", "quantity": 20, "threshold": 10},
    ]

    with patch("app.api.stockwatch.get_data_source", return_value=mock_source):
        resp = await client.post("/stockwatch/check")

    assert resp.status_code == 201
    body = resp.json()
    assert body["low_stock_count"] == 0
    assert body["purchase_order"] == []


async def test_get_check(client):
    mock_source = MagicMock()
    mock_source.get_items.return_value = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10},
    ]

    with patch("app.api.stockwatch.get_data_source", return_value=mock_source):
        create_resp = await client.post("/stockwatch/check")
    check_id = create_resp.json()["id"]

    resp = await client.get(f"/stockwatch/checks/{check_id}")

    assert resp.status_code == 200
    assert resp.json()["id"] == check_id


async def test_get_check_not_found(client):
    resp = await client.get("/stockwatch/checks/999999")

    assert resp.status_code == 404
