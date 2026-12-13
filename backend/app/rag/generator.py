import logging
import re

from app.config import get_settings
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
        scored_lines = sorted(
            (
                (
                    sum(
                        1
                        for term in query_terms
                        if term in line.lower()
                    ),
                    line,
                )
                for line in lines
            ),
            key=lambda item: item[0],
            reverse=True,
        )
        selected = [
            line
            for score, line in scored_lines
            if score > 0 or not query_terms
        ][-8:]
        if not selected:
            selected = lines[:8]
        excerpts.append(
            f"[{chunk['file_path']}:{chunk['start_line']}-{chunk['end_line']}]\n"
            + "\n".join(selected)
        )

    return (
        "LLM generation is unavailable. The following extractive answer was "
        "assembled from the retrieved source context:\n\n"
        + "\n\n".join(excerpts)
    )


def _fallback_answer(question: str, chunks: list[dict]) -> str:
    return _extractive_fallback(question, chunks)


def generate_answer(question: str, chunks: list[dict]) -> tuple[str, str, str | None]:
    """Generate a grounded LLM response or a transparent non-LLM fallback."""
    settings = get_settings()
    config = settings.llm_config
    if not config.is_configured:
        return (
            _fallback_answer(question, chunks),
            "extractive-fallback",
            f"{config.missing_setting} is not configured for the "
            f"'{config.provider}' LLM provider.",
        )

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=config.timeout_seconds,
            max_retries=config.max_retries,
        )
        response = client.chat.completions.create(
            model=config.model,
            messages=build_messages(question, chunks),
            temperature=0,
        )
        if not response.choices:
            return (
                _fallback_answer(question, chunks),
                "extractive-fallback",
                f"{config.provider} returned no choices.",
            )
        answer = response.choices[0].message.content
        if answer:
            return answer, config.provider, None
        return (
            _fallback_answer(question, chunks),
            "extractive-fallback",
            f"{config.provider} returned an empty response.",
        )
    except Exception as error:
        logger.exception("%s answer generation failed", config.provider)
        return (
            _fallback_answer(question, chunks),
            "extractive-fallback",
            f"{config.provider} generation failed: "
            f"{type(error).__name__}: {str(error)[:240]}",
        )
