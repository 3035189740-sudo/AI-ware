from app.services.knowledge_base import knowledge_base


def retrieve(question: str, top_k: int = 3) -> list[dict]:
    return knowledge_base.search(question, top_k=top_k)
