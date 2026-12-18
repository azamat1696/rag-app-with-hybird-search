import uuid

from fastapi import APIRouter
from pydantic import BaseModel
from rag.pipline import ask

router = APIRouter(prefix="/chat",tags=["chat"])

class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None

class ChatResponse(BaseModel):
    answer: str
    question: str

@router.post("/")
async def chat(request: ChatRequest):
    if request.session_id is None:
        request.session_id = str(uuid.uuid4())
    answer = ask(request.question, request.session_id)
    return answer #ChatResponse(answer=answer, question=request.question)