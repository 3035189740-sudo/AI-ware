from __future__ import annotations

import re

from app.agents.inventory_agent import InventoryAgent
from app.agents.purchase_agent import PurchaseAgent
from app.agents.rag_agent import KnowledgeAgent
from app.agents.report_agent import ReportAgent


class AgentCoordinator:
    def __init__(self) -> None:
        self.inventory_agent = InventoryAgent()
        self.purchase_agent = PurchaseAgent()
        self.knowledge_agent = KnowledgeAgent()
        self.report_agent = ReportAgent()

    def route(self, message: str) -> dict:
        intent = self.recognize_intent(message)
        product_id = self._extract_product_id(message)

        if intent == "purchase":
            result = self.purchase_agent.answer(message, product_id=product_id)
        elif intent == "report":
            data = self.report_agent.daily()
            result = {
                "answer": (
                    f"今日入库 {data['inbound']}件，出库 {data['outbound']}件，"
                    f"库存预警 {data['warning']}项，周转率 {data['turnover_rate']}。"
                ),
                "data": data,
            }
        elif intent == "knowledge":
            result = self.knowledge_agent.answer(message)
        else:
            result = self.inventory_agent.answer(message, product_id=product_id)

        return {"intent": intent, **result}

    def recognize_intent(self, message: str) -> str:
        lowered = message.lower()
        if any(word in lowered for word in ["补货", "采购", "purchase", "recommend"]):
            return "purchase"
        if any(word in lowered for word in ["报表", "日报", "周转", "kpi", "report"]):
            return "report"
        if any(word in lowered for word in ["sop", "规范", "危险品", "手册", "制度", "如何存放"]):
            return "knowledge"
        return "inventory"

    def _extract_product_id(self, message: str) -> int | None:
        match = re.search(r"(?:product_id|商品id|id)\s*[:：]?\s*(\d+)", message, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
        return None


agent_coordinator = AgentCoordinator()
