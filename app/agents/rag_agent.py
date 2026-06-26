from app.services.knowledge_base import knowledge_base


class KnowledgeAgent:
    name = "knowledge"

    def answer(self, question: str) -> dict:
        return knowledge_base.answer(question)
