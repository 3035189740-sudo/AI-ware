from app.services.warehouse_store import warehouse_store


def query_stock(product_id: int) -> dict | None:
    item = warehouse_store.get_inventory(product_id)
    if item is None:
        return None
    return item.__dict__ | {"status": item.status}


def query_low_stock() -> list[dict]:
    return [item.__dict__ | {"status": item.status} for item in warehouse_store.low_stock_items()]


def find_stock_by_text(text: str) -> dict | None:
    item = warehouse_store.find_inventory_by_name(text)
    if item is None:
        return None
    return item.__dict__ | {"status": item.status}
