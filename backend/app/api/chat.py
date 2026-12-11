from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from app.services.rag_service import answer_question
from app.api.auth import get_current_user
from app.models import User

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
    document_id: Optional[str] = None

@router.post("/chat")
async def chat_with_documents(
    request: ChatRequest,
    current_user: User = Depends(get_current_user) # Protect the chat route too!
):
    try:
        result = answer_question(request.query, request.document_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))