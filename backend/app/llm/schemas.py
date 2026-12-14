from dataclasses import dataclass


@dataclass(frozen=True)
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass(frozen=True)
class LLMResponse:
    content: str
    provider: str
    model: str
    usage: TokenUsage
    finish_reason: str | None = None

    def __iter__(self):
        # Backward compatibility for callers that previously unpacked a tuple.
        yield self.content
        yield self.provider
        yield None
