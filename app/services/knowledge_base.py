from __future__ import annotations

import re
from pathlib import Path


TOKEN_PATTERN = re.compile(r"[\w\u4e00-\u9fff]+")


class KnowledgeBase:
    """Lightweight keyword retriever for local development.

    The public methods mirror a future vector-store service so Milvus can be
    introduced without changing API handlers or agents.
    """

    def __init__(self, data_path: Path | None = None, chunk_size: int = 500, overlap: int = 100) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.data_path = data_path or Path("data") / "knowledge_base.md"
        self._chunks: list[dict[str, str]] = []
        self.load_seed_documents()

    def load_seed_documents(self) -> None:
        if self.data_path.exists():
            self.add_document(self.data_path.read_text(encoding="utf-8"), source=str(self.data_path))

    def add_document(self, text: str, source: str) -> int:
        chunks = self._split_text(text)
        for index, chunk in enumerate(chunks, start=1):
            self._chunks.append({"source": f"{source}#chunk-{index}", "text": chunk})
        return len(chunks)

    def search(self, question: str, top_k: int = 3) -> list[dict[str, str | int]]:
        query_terms = set(self._tokens(question))
        scored: list[dict[str, str | int]] = []
        for chunk in self._chunks:
            terms = set(self._tokens(chunk["text"]))
            score = len(query_terms & terms)
            if score:
                scored.append({**chunk, "score": score})
        scored.sort(key=lambda item: int(item["score"]), reverse=True)
        return scored[:top_k]

    def answer(self, question: str) -> dict:
        matches = self.search(question)
        if not matches:
            return {
                "answer": "知识库中暂未检索到直接答案，请补充相关SOP或操作手册后再查询。",
                "sources": [],
            }
        facts = "；".join(str(match["text"]).strip().replace("\n", " ") for match in matches)
        answer = f"根据知识库：{facts}"
        return {
            "answer": answer,
            "sources": [str(match["source"]) for match in matches],
        }

    def _split_text(self, text: str) -> list[str]:
        cleaned = re.sub(r"\n{3,}", "\n\n", text.strip())
        if not cleaned:
            return []
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n", cleaned) if part.strip()]
        if paragraphs and max(len(part) for part in paragraphs) <= self.chunk_size:
            return paragraphs
        chunks: list[str] = []
        start = 0
        while start < len(cleaned):
            end = min(start + self.chunk_size, len(cleaned))
            chunks.append(cleaned[start:end])
            if end == len(cleaned):
                break
            start = max(0, end - self.overlap)
        return chunks

    def _tokens(self, text: str) -> list[str]:
        tokens = [token.lower() for token in TOKEN_PATTERN.findall(text)]
        chinese_chars = re.findall(r"[\u4e00-\u9fff]", text)
        tokens.extend("".join(chinese_chars[index : index + 2]) for index in range(len(chinese_chars) - 1))
        tokens.extend(chinese_chars)
        return tokens


knowledge_base = KnowledgeBase()
