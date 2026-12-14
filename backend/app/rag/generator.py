import logging
import re

from app.config import Settings, get_settings
from app.llm.exceptions import LLMConfigurationError, LLMError
from app.llm.factory import get_llm_provider
from app.llm.schemas import LLMResponse, TokenUsage
from app.rag.prompt import build_messages

logger = logging.getLogger(__name__)


def _extractive_fallback(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "I could not find relevant indexed code for that question."

    query_terms = {
        term
        for term in re.findall(r"[a-zA-Z0-9_]+", question.lower())
        if len(term) > 2
    }
    excerpts = []
    for chunk in chunks[:5]:
        lines = chunk["code"].splitlines()
        selected = [
            line
            for line in lines
            if not query_terms or any(term in line.lower() for term in query_terms)
        ][-8:] or lines[:8]
        excerpts.append(
            f"[{chunk['file_path']}:{chunk['start_line']}-{chunk['end_line']}]\n"
            + "\n".join(selected)
        )
    return "Extractive fallback:\n\n" + "\n\n".join(excerpts)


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
        if settings.llm_allow_fallback:
            return LLMResponse(
                content=_extractive_fallback(question, chunks),
                provider="extractive-fallback",
                model="none",
                usage=TokenUsage(),
                finish_reason="fallback",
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
        if settings.llm_allow_fallback:
            return LLMResponse(
                content=_extractive_fallback(question, chunks),
                provider="extractive-fallback",
                model="none",
                usage=TokenUsage(),
                finish_reason="fallback",
            )
        raise LLMConfigurationError(
            "The selected LLM provider could not be initialized."
        ) from error

    if not response.content or not response.content.strip():
        raise LLMConfigurationError("The selected LLM provider returned no text.")
    return response
