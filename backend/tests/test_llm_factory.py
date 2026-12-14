from app.config import Settings
from app.llm.factory import get_llm_provider
from app.llm.providers import (
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
    OpenAIProvider,
)


def test_provider_switching_through_settings() -> None:
    cases = [
        ("openai", OpenAIProvider, "openai-key", "openai-model"),
        ("gemini", GeminiProvider, "gemini-key", "gemini-model"),
        ("groq", GroqProvider, "groq-key", "groq-model"),
        ("ollama", OllamaProvider, None, "ollama-model"),
    ]

    for provider, provider_type, api_key, model in cases:
        settings = Settings(
            _env_file=None,
            llm_provider=provider,
            llm_api_key=api_key,
            llm_model=model,
        )
        assert isinstance(get_llm_provider(settings), provider_type)
