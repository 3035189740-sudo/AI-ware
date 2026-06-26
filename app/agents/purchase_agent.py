from app.tools.inventory_tool import find_stock_by_text
from app.tools.purchase_tool import create_purchase_order, recommend_purchase


class PurchaseAgent:
    name = "purchase"

    def answer(self, message: str, product_id: int | None = None, create_order: bool = False) -> dict:
        if product_id is None:
            item = find_stock_by_text(message)
            product_id = item["product_id"] if item else None
        if product_id is None:
            return {"answer": "请提供需要补货的商品ID或商品名称。", "data": None}

        recommendation = recommend_purchase(product_id)
        if create_order:
            order = create_purchase_order(product_id, recommendation["recommend"])
            return {
                "answer": f"已生成采购单 {order.order_id}，建议采购 {order.count}件。",
                "data": order,
            }
        return {"answer": recommendation["reason"], "data": recommendation}
