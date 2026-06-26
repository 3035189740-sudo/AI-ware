from fastapi import APIRouter, File, UploadFile

from app.models.schemas import RagChatRequest, RagChatResponse, UploadResponse
from app.services.knowledge_base import knowledge_base

router = APIRouter(prefix="/api/rag", tags=["rag"])


@router.post("/upload", response_model=UploadResponse)
async def upload_knowledge(file: UploadFile = File(...)) -> UploadResponse:
    raw = await file.read()
    text = raw.decode("utf-8", errors="ignore")
    chunks = knowledge_base.add_document(text, source=file.filename or "upload")
    return UploadResponse(status="success", chunks=chunks)


@router.post("/chat", response_model=RagChatResponse)
def rag_chat(payload: RagChatRequest) -> RagChatResponse:
    result = knowledge_base.answer(payload.question)
    return RagChatResponse(answer=result["answer"], sources=result["sources"])
