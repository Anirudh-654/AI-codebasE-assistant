from abc import ABC, abstractmethod
from typing import Any

from app.llm.schemas import LLMResponse


class BaseLLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        **kwargs: Any,
    ) -> LLMResponse:
        ...

    @abstractmethod
    def health_check(self) -> dict:
        ...

    @abstractmethod
    def get_model_name(self) -> str:
        ...
