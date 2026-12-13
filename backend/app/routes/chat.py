from fastapi import APIRouter, HTTPException

from app.schemas.api import ChatRequest, ChatResponse
from app.services.chat_service import answer_question
from app.services.repository_service import RepositoryNotFoundError

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> dict:
    try:
        return answer_question(
            request.repository_id, request.question, request.use_graph_context
        )
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
