from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROVIDER_BASE_URLS = {
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "google": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "gemini": "https://generativelanguage.googleapis.com",
    "ollama": "http://localhost:11434/v1",
}


class LLMConfig:
    def __init__(
        self,
        provider: str,
        api_key: str | None,
        model: str | None,
        base_url: str | None,
        timeout_seconds: float,
        max_retries: int,
        temperature: float,
        max_tokens: int,
    ) -> None:
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.temperature = temperature
        self.max_tokens = max_tokens

    @property
    def missing_setting(self) -> str | None:
        if self.provider == "not-configured":
            return "provider"
        if self.provider != "ollama" and not self.api_key:
            return "API key"
        if not self.model:
            return "model"
        if self.provider in {"custom", "openrouter"} and not self.base_url:
            return "base URL"
        return None

    @property
    def is_configured(self) -> bool:
        return self.missing_setting is None


class Settings(BaseSettings):
    """Runtime configuration, loaded from backend/.env when present."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        extra="ignore",
    )

    qdrant_url: str = "http://localhost:6333"
    llm_provider: str | None = None
    llm_api_key: str | None = None
    llm_model: str | None = None
    llm_base_url: str | None = None
    llm_timeout_seconds: float = Field(default=45.0, gt=0)
    llm_max_retries: int = Field(default=2, ge=0)
    llm_temperature: float = Field(default=0.2, ge=0, le=2)
    llm_max_tokens: int = Field(default=4096, gt=0)
    llm_context_chars: int = Field(default=24_000, gt=0)
    llm_require_generation: bool = True
    llm_allow_fallback: bool = False
    openai_api_key: str | None = None
    openai_model: str | None = None
    openai_base_url: str | None = None
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    gemini_base_url: str | None = None
    groq_api_key: str | None = None
    groq_model: str | None = None
    groq_base_url: str | None = None
    ollama_model: str | None = None
    ollama_base_url: str = "http://localhost:11434"
    frontend_origins: str = "http://localhost:5173"
    max_repository_files: int = 5000
    max_repository_file_bytes: int = 1_000_000

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origins.split(",") if origin.strip()]

    @property
    def data_dir(self) -> Path:
        return Path(__file__).resolve().parents[1] / "data"

    @property
    def repository_dir(self) -> Path:
        return self.data_dir / "repositories"

    @property
    def llm_config(self) -> LLMConfig:
        provider = (self.llm_provider or "").strip().lower()
        if not provider and (self.openai_api_key or self.openai_model):
            provider = "openai"
        if not provider:
            provider = "not-configured"
        if provider == "google":
            provider = "gemini"

        api_key = self.llm_api_key
        model = self.llm_model
        base_url = (self.llm_base_url or "").strip() or None

        if provider == "openai":
            api_key = api_key or self.openai_api_key
            model = model or self.openai_model
            base_url = base_url or self.openai_base_url
        elif provider == "gemini":
            api_key = api_key or self.gemini_api_key
            model = model or self.gemini_model
            base_url = base_url or self.gemini_base_url
        elif provider == "groq":
            api_key = api_key or self.groq_api_key
            model = model or self.groq_model
            base_url = (
                base_url
                or self.groq_base_url
                or PROVIDER_BASE_URLS[provider]
            )
        elif provider == "ollama":
            api_key = api_key or "ollama"
            model = model or self.ollama_model
            base_url = base_url or self.ollama_base_url
        else:
            base_url = base_url or PROVIDER_BASE_URLS.get(provider)

        if provider == "gemini" and base_url in {
            "https://generativelanguage.googleapis.com",
            "https://generativelanguage.googleapis.com/",
        }:
            base_url = PROVIDER_BASE_URLS[provider]

        return LLMConfig(
            provider,
            api_key,
            model,
            base_url,
            self.llm_timeout_seconds,
            self.llm_max_retries,
            self.llm_temperature,
            self.llm_max_tokens,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
