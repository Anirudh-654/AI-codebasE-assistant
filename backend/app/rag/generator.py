import logging
from app.config import Settings, get_settings
from app.llm.exceptions import (
    LLMConfigurationError,
    LLMEmptyResponseError,
    LLMError,
    LLMProviderUnavailableError,
)
from app.llm.factory import get_llm_provider
from app.llm.schemas import LLMResponse
from app.rag.prompt import build_messages

logger = logging.getLogger(__name__)


def generate_answer(
    question: str,
    chunks: list[dict],
    history: list[dict] | None = None,
    settings: Settings | None = None,
) -> LLMResponse:
    """Generate a grounded answer with the selected provider."""
    settings = settings or get_settings()
    config = settings.llm_config
    if not config.is_configured:
        error = LLMConfigurationError(
            f"{config.missing_setting} is not configured for "
            f"the '{config.provider}' LLM provider."
        )
        raise error

    provider = get_llm_provider(settings)
    messages = build_messages(
        question,
        chunks,
        history=history,
        max_context_chars=settings.llm_context_chars,
    )
    try:
        response = provider.generate(
            system_prompt=messages[0]["content"],
            user_prompt=messages[1]["content"],
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )
    except LLMError:
        logger.exception("%s answer generation failed", config.provider)
        raise
    except Exception as error:
        logger.exception("%s answer generation failed", config.provider)
        raise LLMProviderUnavailableError(
            "The selected LLM provider could not be initialized."
        ) from error

    if not isinstance(response, LLMResponse):
        raise LLMProviderUnavailableError(
            "The selected LLM provider returned an invalid response."
        )
    if not response.content or not response.content.strip():
        raise LLMEmptyResponseError(
            "The selected LLM provider returned no text."
        )
    return response
