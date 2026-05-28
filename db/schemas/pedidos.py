def order_schema(order) -> dict:
    return {
        "id": str(order["_id"]),
        "table_number": order.get("table_number"),
        "items": order.get("items", []),
        "status": order.get("status"),
        "total": order.get("total", 0.0),
        "timestamp": order.get("timestamp")
    }

def orders_schema(orders) -> list:
    return [order_schema(order) for order in orders]