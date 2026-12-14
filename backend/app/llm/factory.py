from app.config import Settings, get_settings
from app.llm.exceptions import LLMConfigurationError
from app.llm.providers import (
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
    OpenAIProvider,
)


def get_llm_provider(settings: Settings | None = None):
    settings = settings or get_settings()
    config = settings.llm_config
    provider = config.provider

    if provider == "openai":
        return OpenAIProvider(config)
    if provider == "gemini":
        return GeminiProvider(config)
    if provider == "groq":
        return GroqProvider(config)
    if provider == "ollama":
        return OllamaProvider(config)
    raise LLMConfigurationError(f"Unsupported LLM provider: {provider}")
