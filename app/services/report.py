def format_report(low_stock_count: int, purchase_order: list[dict]) -> str:
    if not purchase_order:
        return "✅ All stock levels are OK."

    lines = [f"⚠️ {low_stock_count} item(s) low on stock:"]
    for item in purchase_order:
        lines.append(
            f"- {item['name']} ({item['sku']}): {item['quantity']}/{item['threshold']}, "
            f"order {item['order_quantity']}"
        )
    return "\n".join(lines)
