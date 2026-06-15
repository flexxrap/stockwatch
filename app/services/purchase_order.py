def generate_purchase_order(low_stock_items: list[dict]) -> list[dict]:
    """Order enough of each item to bring stock back up to 2x its threshold."""
    return [
        {
            "sku": item["sku"],
            "name": item["name"],
            "quantity": item["quantity"],
            "threshold": item["threshold"],
            "order_quantity": item["threshold"] * 2 - item["quantity"],
        }
        for item in low_stock_items
    ]
