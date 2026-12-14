from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.llm.exceptions import (
    LLMAuthenticationError,
    LLMConfigurationError,
    LLMConnectionError,
    LLMEmptyResponseError,
    LLMError,
    LLMModelNotFoundError,
    LLMProviderUnavailableError,
    LLMRateLimitError,
    LLMTimeoutError,
)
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
    except LLMError as error:
        status = 503
        if isinstance(error, LLMAuthenticationError):
            status = 401
        elif isinstance(error, LLMRateLimitError):
            status = 429
        elif isinstance(error, LLMTimeoutError):
            status = 504
        elif isinstance(error, LLMModelNotFoundError):
            status = 404
        elif isinstance(
            error,
            (LLMConfigurationError, LLMEmptyResponseError),
        ):
            status = 400
        elif isinstance(
            error,
            (LLMConnectionError, LLMProviderUnavailableError),
        ):
            status = 503
        provider = get_settings().llm_config.provider
        raise HTTPException(
            status_code=status,
            detail={
                "success": False,
                "error": {"code": error.code, "message": str(error)},
                "generation": {"status": "failed", "provider": provider},
            },
        ) from error
