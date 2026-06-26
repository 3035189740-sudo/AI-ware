from app.models.entities import PurchaseOrder
from app.services.warehouse_store import warehouse_store


def recommend_purchase(product_id: int) -> dict:
    return warehouse_store.recommend_purchase(product_id)


def create_purchase_order(product_id: int, count: int | None = None) -> PurchaseOrder:
    return warehouse_store.create_purchase_order(product_id, count)
