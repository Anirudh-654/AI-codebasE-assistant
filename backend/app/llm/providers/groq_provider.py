from typing import Any

from app.config import LLMConfig
from app.llm.base import BaseLLMProvider
from app.llm.exceptions import (
    LLMAuthenticationError,
    LLMConnectionError,
    LLMEmptyResponseError,
    LLMModelNotFoundError,
    LLMProviderUnavailableError,
    LLMRateLimitError,
    LLMTimeoutError,
)
from app.llm.schemas import LLMResponse, TokenUsage


class GroqProvider(BaseLLMProvider):
    def __init__(
        self,
        config: LLMConfig,
        client_factory: Any = None,
    ) -> None:
        self.config = config
        self.client_factory = client_factory

    def _client(self):
        if self.client_factory:
            client_type = self.client_factory
        else:
            try:
                from groq import Groq
            except ImportError as error:
                raise LLMProviderUnavailableError(
                    "The Groq SDK is not installed."
                ) from error
            client_type = Groq
        return client_type(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout_seconds,
            max_retries=self.config.max_retries,
        )

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        **kwargs: Any,
    ) -> LLMResponse:
        try:
            response = self._client().chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=kwargs.get("temperature", 0.2),
                max_tokens=kwargs.get("max_tokens", 4096),
            )
        except Exception as error:
            self._translate(error)

        content = response.choices[0].message.content if response.choices else None
        if not content or not content.strip():
            raise LLMEmptyResponseError("Groq returned an empty response.")
        usage = getattr(response, "usage", None)
        return LLMResponse(
            content=content.strip(),
            provider="groq",
            model=self.config.model or "",
            usage=TokenUsage(
                prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
                completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
                total_tokens=getattr(usage, "total_tokens", 0) or 0,
            ),
            finish_reason=getattr(response.choices[0], "finish_reason", None),
        )

    def _translate(self, error: Exception) -> None:
        name = type(error).__name__.lower()
        message = str(error).lower()
        status = getattr(error, "status_code", None)
        if status == 401 or "authentication" in message or "api key" in message:
            raise LLMAuthenticationError("Groq authentication failed.") from error
        if status == 429 or "rate limit" in message:
            raise LLMRateLimitError("Groq rate limit exceeded.") from error
        if (
            status == 404
            and "model" in message
            and "not found" in message
        ):
            raise LLMModelNotFoundError("The selected Groq model was not found.") from error
        if "timeout" in name or "timeout" in message:
            raise LLMTimeoutError("Groq request timed out.") from error
        if "connection" in name or "connection" in message:
            raise LLMConnectionError("Could not connect to Groq.") from error
        raise LLMProviderUnavailableError("Groq generation failed.") from error

    def health_check(self) -> dict:
        try:
            models = self._client().models.list()
            available = any(
                getattr(item, "id", None) == self.config.model
                for item in models.data
            )
            return {"connected": True, "model_available": available}
        except Exception as error:
            self._translate(error)
            return {"connected": False, "model_available": False}

    def get_model_name(self) -> str:
        return self.config.model or ""
