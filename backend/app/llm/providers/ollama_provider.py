from typing import Any

from app.config import LLMConfig
from app.llm.base import BaseLLMProvider
from app.llm.exceptions import (
    LLMConnectionError,
    LLMEmptyResponseError,
    LLMModelNotFoundError,
    LLMProviderUnavailableError,
    LLMTimeoutError,
)
from app.llm.schemas import LLMResponse, TokenUsage


class OllamaProvider(BaseLLMProvider):
    def __init__(self, config: LLMConfig) -> None:
        self.config = config

    def _client(self):
        try:
            from ollama import Client
        except ImportError as error:
            raise LLMProviderUnavailableError(
                "The Ollama SDK is not installed."
            ) from error
        return Client(host=self.config.base_url)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        **kwargs: Any,
    ) -> LLMResponse:
        try:
            response = self._client().chat(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                options={
                    "temperature": kwargs.get("temperature", 0.2),
                    "num_predict": kwargs.get("max_tokens", 4096),
                },
            )
        except Exception as error:
            self._translate(error)

        message = getattr(response, "message", None)
        content = getattr(message, "content", None)
        if not content or not content.strip():
            raise LLMEmptyResponseError("Ollama returned an empty response.")
        return LLMResponse(
            content=content.strip(),
            provider="ollama",
            model=self.config.model or "",
            usage=TokenUsage(
                prompt_tokens=getattr(response, "prompt_eval_count", 0) or 0,
                completion_tokens=getattr(response, "eval_count", 0) or 0,
                total_tokens=(
                    (getattr(response, "prompt_eval_count", 0) or 0)
                    + (getattr(response, "eval_count", 0) or 0)
                ),
            ),
            finish_reason=getattr(response, "done_reason", None),
        )

    def _translate(self, error: Exception) -> None:
        name = type(error).__name__.lower()
        message = str(error).lower()
        if "not found" in message or "model" in message and "pull" in message:
            raise LLMModelNotFoundError(
                "The selected Ollama model is not available locally."
            ) from error
        if "timeout" in name or "timeout" in message:
            raise LLMTimeoutError("Ollama request timed out.") from error
        if "connection" in name or "connection" in message:
            raise LLMConnectionError("Could not connect to Ollama.") from error
        raise LLMProviderUnavailableError("Ollama generation failed.") from error

    def health_check(self) -> dict:
        try:
            models = self._client().list()
            model_names = {
                getattr(item, "model", getattr(item, "name", ""))
                for item in getattr(models, "models", [])
            }
            available = self.config.model in model_names
            return {"connected": True, "model_available": available}
        except Exception as error:
            self._translate(error)
            return {"connected": False, "model_available": False}

    def get_model_name(self) -> str:
        return self.config.model or ""
