from fastapi import APIRouter

from app.graph.workflow import run_workflow
from app.models.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    result = run_workflow(payload.message)
    return ChatResponse(answer=result["answer"], intent=result["intent"], data=result.get("data"))
