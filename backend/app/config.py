from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROVIDER_BASE_URLS = {
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "google": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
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
    ) -> None:
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    @property
    def missing_setting(self) -> str | None:
        if not self.api_key:
            return "API key"
        if not self.model:
            return "model"
        if self.provider != "openai" and not self.base_url:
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
    llm_provider: str = "openai"
    llm_api_key: str | None = None
    llm_model: str | None = None
    llm_base_url: str | None = None
    llm_timeout_seconds: float = 45.0
    llm_max_retries: int = 2
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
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
        provider = self.llm_provider.strip().lower()
        if provider == "gemini":
            provider = "google"

        api_key = self.llm_api_key
        model = self.llm_model
        base_url = (self.llm_base_url or "").strip() or None

        if provider == "openai":
            api_key = api_key or self.openai_api_key
            model = model or self.openai_model
        elif provider == "ollama":
            api_key = api_key or "ollama"
            base_url = base_url or PROVIDER_BASE_URLS[provider]
        else:
            base_url = base_url or PROVIDER_BASE_URLS.get(provider)

        if provider == "google" and base_url in {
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
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
