def product_schema(product) -> dict:
    return {
        "id": str(product["_id"]),
        "name": product.get("name"),
        "description": product.get("description"),
        "price": product.get("price"),
        "category": product.get("category"),
        "available": product.get("available"),
        "image_url": product.get("image_url") # NUEVO CAMPO
    }

def products_schema(products) -> list:
    return [product_schema(product) for product in products]