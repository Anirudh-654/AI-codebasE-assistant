from app.config import Settings
from app.llm.exceptions import (
    LLMConfigurationError,
    LLMProviderUnavailableError,
)
from app.llm.schemas import LLMResponse, TokenUsage
from app.rag import generator


def test_generator_uses_selected_provider(monkeypatch) -> None:
    calls = {}

    class FakeProvider:
        def generate(self, system_prompt, user_prompt, **kwargs):
            calls["system_prompt"] = system_prompt
            calls["user_prompt"] = user_prompt
            calls.update(kwargs)
            return LLMResponse(
                content="Grounded answer",
                provider="groq",
                model="groq-model",
                usage=TokenUsage(),
            )

    monkeypatch.setattr(
        generator,
        "get_llm_provider",
        lambda settings: FakeProvider(),
    )
    monkeypatch.setattr(
        generator,
        "get_settings",
        lambda: Settings(
            _env_file=None,
            llm_provider="groq",
            llm_api_key="groq-key",
            llm_model="groq-model",
            llm_timeout_seconds=15,
            llm_max_retries=3,
        ),
    )

    answer, provider, note = generator.generate_answer("Question?", [])

    assert answer == "Grounded answer"
    assert provider == "groq"
    assert note is None
    assert calls["temperature"] == 0.2
    assert calls["max_tokens"] == 4096
    assert "Repository context" in calls["user_prompt"]


def test_strict_mode_never_returns_fallback() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key=None,
        groq_api_key=None,
        llm_model="groq-model",
        llm_require_generation=True,
        llm_allow_fallback=False,
    )

    try:
        generator.generate_answer("Question?", [], settings=settings)
    except LLMConfigurationError as error:
        assert "API key" in str(error)
    else:
        raise AssertionError("Strict generation must fail when configuration is missing")


def test_allow_fallback_flag_cannot_disable_strict_generation() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key=None,
        groq_api_key=None,
        llm_model="groq-model",
        llm_require_generation=True,
        llm_allow_fallback=True,
    )

    try:
        generator.generate_answer("Question?", [], settings=settings)
    except LLMConfigurationError:
        pass
    else:
        raise AssertionError("LLM_ALLOW_FALLBACK must not enable extractive fallback")


def test_unexpected_provider_failure_is_structured(monkeypatch) -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key="key",
        llm_model="groq-model",
    )

    class BrokenProvider:
        def generate(self, **kwargs):
            raise RuntimeError("broken")

    monkeypatch.setattr(
        generator,
        "get_llm_provider",
        lambda settings: BrokenProvider(),
    )
    try:
        generator.generate_answer("Question?", [], settings=settings)
    except LLMProviderUnavailableError as error:
        assert error.code == "LLM_PROVIDER_UNAVAILABLE"
    else:
        raise AssertionError("Unexpected provider failures must be structured")
