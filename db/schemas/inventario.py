def inventory_schema(record) -> dict:
    return {
        "id": str(record["_id"]),
        "product_id": record.get("product_id"),
        "product_name": record.get("product_name"),
        "total_ordered": record.get("total_ordered", 0),
        "total_prepared": record.get("total_prepared", 0),
        "total_cancelled": record.get("total_cancelled", 0)
    }

def inventories_schema(records) -> list:
    return [inventory_schema(record) for record in records]