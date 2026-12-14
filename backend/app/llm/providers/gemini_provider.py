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


class GeminiProvider(BaseLLMProvider):
    def __init__(self, config: LLMConfig) -> None:
        self.config = config

    def _client(self):
        try:
            from google import genai
            from google.genai import types
        except ImportError as error:
            raise LLMProviderUnavailableError(
                "The Google Gen AI SDK is not installed."
            ) from error
        if self.config.base_url:
            return genai.Client(
                api_key=self.config.api_key,
                http_options=types.HttpOptions(base_url=self.config.base_url),
            )
        return genai.Client(api_key=self.config.api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        **kwargs: Any,
    ) -> LLMResponse:
        try:
            from google.genai import types

            client = self._client()
            response = client.models.generate_content(
                model=self.config.model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=kwargs.get("temperature", 0.2),
                    max_output_tokens=kwargs.get("max_tokens", 4096),
                ),
            )
        except Exception as error:
            self._translate(error)

        content = getattr(response, "text", None)
        if not content or not content.strip():
            raise LLMEmptyResponseError("Gemini returned an empty response.")
        usage = getattr(response, "usage_metadata", None)
        return LLMResponse(
            content=content.strip(),
            provider="gemini",
            model=self.config.model or "",
            usage=TokenUsage(
                prompt_tokens=getattr(usage, "prompt_token_count", 0) or 0,
                completion_tokens=getattr(usage, "candidates_token_count", 0) or 0,
                total_tokens=getattr(usage, "total_token_count", 0) or 0,
            ),
            finish_reason=str(
                getattr(response, "finish_reason", None) or ""
            ) or None,
        )

    def _translate(self, error: Exception) -> None:
        name = type(error).__name__.lower()
        message = str(error).lower()
        status = getattr(error, "status_code", None)
        if status == 401 or "api key" in message or "authentication" in message:
            raise LLMAuthenticationError("Gemini authentication failed.") from error
        if status == 429 or "rate limit" in message or "resource exhausted" in message:
            raise LLMRateLimitError("Gemini rate limit exceeded.") from error
        if status == 404 or "model" in message and "not found" in message:
            raise LLMModelNotFoundError("The selected Gemini model was not found.") from error
        if "timeout" in name or "timeout" in message:
            raise LLMTimeoutError("Gemini request timed out.") from error
        if "connection" in name or "connection" in message:
            raise LLMConnectionError("Could not connect to Gemini.") from error
        raise LLMProviderUnavailableError("Gemini generation failed.") from error

    def health_check(self) -> dict:
        try:
            client = self._client()
            models = client.models.list()
            available = any(
                self.config.model in getattr(item, "name", "")
                for item in models
            )
            return {"connected": True, "model_available": available}
        except Exception as error:
            self._translate(error)
            return {"connected": False, "model_available": False}

    def get_model_name(self) -> str:
        return self.config.model or ""
