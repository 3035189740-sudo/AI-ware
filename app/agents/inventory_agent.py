from app.tools.inventory_tool import find_stock_by_text, query_low_stock, query_stock


class InventoryAgent:
    name = "inventory"

    def answer(self, message: str, product_id: int | None = None) -> dict:
        asks_for_warning_list = any(word in message for word in ["低于", "预警", "告警"]) or (
            "哪些" in message and "安全库存" in message
        )
        if asks_for_warning_list and product_id is None:
            warnings = query_low_stock()
            if not warnings:
                return {"answer": "当前没有低于安全库存的商品。", "data": {"warnings": []}}
            names = "、".join(f"{item['product_name']}({item['quantity']}/{item['safe_stock']})" for item in warnings)
            return {"answer": f"当前低于安全库存的商品有：{names}。", "data": {"warnings": warnings}}

        item = query_stock(product_id) if product_id else find_stock_by_text(message)
        if item is None:
            return {"answer": "没有找到对应商品，请提供商品ID或完整商品名称。", "data": None}

        status_text = {
            "normal": "正常",
            "attention": "接近安全线",
            "warning": "低于安全库存",
        }.get(item["status"], item["status"])
        answer = (
            f"{item['product_name']}当前库存 {item['quantity']}{item['unit']}，"
            f"安全库存 {item['safe_stock']}{item['unit']}，状态：{status_text}。"
        )
        return {"answer": answer, "data": item}
