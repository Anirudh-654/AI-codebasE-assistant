import logging

from app.config import get_settings
from app.rag.prompt import build_messages

logger = logging.getLogger(__name__)


def _fallback_answer(chunks: list[dict]) -> str:
    if not chunks:
        return "I could not find relevant indexed code for that question."
    return (
        "The relevant code was retrieved, but an LLM explanation is unavailable. "
        "Check the generation note below, correct the LLM configuration, and retry. "
        "The source citations remain available for inspection."
    )


def generate_answer(question: str, chunks: list[dict]) -> tuple[str, str, str | None]:
    """Generate a grounded LLM response or a transparent non-LLM fallback."""
    settings = get_settings()
    config = settings.llm_config
    if not config.is_configured:
        return (
            _fallback_answer(chunks),
            "extractive-fallback",
            f"{config.missing_setting} is not configured for the "
            f"'{config.provider}' LLM provider.",
        )

    try:
        from openai import OpenAI

        client = OpenAI(api_key=config.api_key, base_url=config.base_url)
        response = client.chat.completions.create(
            model=config.model,
            messages=build_messages(question, chunks),
            temperature=0,
        )
        answer = response.choices[0].message.content
        if answer:
            return answer, config.provider, None
        return (
            _fallback_answer(chunks),
            "extractive-fallback",
            f"{config.provider} returned an empty response.",
        )
    except Exception as error:
        logger.exception("%s answer generation failed", config.provider)
        return (
            _fallback_answer(chunks),
            "extractive-fallback",
            f"{config.provider} generation failed: "
            f"{type(error).__name__}: {str(error)[:240]}",
        )
