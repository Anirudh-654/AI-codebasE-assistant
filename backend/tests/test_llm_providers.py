from types import SimpleNamespace

import pytest

from app.config import Settings
from app.llm.exceptions import LLMEmptyResponseError
from app.llm.factory import get_llm_provider
from app.llm.providers import GeminiProvider, GroqProvider, OllamaProvider, OpenAIProvider
from app.llm.schemas import LLMResponse


@pytest.mark.parametrize(
    "provider_name",
    ["openai", "gemini", "groq", "ollama"],
)
def test_provider_success_response(monkeypatch, provider_name) -> None:
    settings = Settings(
        _env_file=None,
        llm_provider=provider_name,
        llm_api_key="key" if provider_name != "ollama" else None,
        llm_model="test-model",
    )
    provider = get_llm_provider(settings)
    calls = []

    if provider_name in {"openai", "groq"}:
        def create(**kwargs):
            calls.append(kwargs)
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(content="generated"),
                        finish_reason="stop",
                    )
                ],
                usage=SimpleNamespace(
                    prompt_tokens=2,
                    completion_tokens=1,
                    total_tokens=3,
                ),
            )

        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(
                    create=create,
                )
            )
        )
    elif provider_name == "gemini":
        monkeypatch.setattr(
            provider,
            "types_module",
            SimpleNamespace(
                GenerateContentConfig=lambda **kwargs: kwargs,
            ),
        )

        def generate_content(**kwargs):
            calls.append(kwargs)
            return SimpleNamespace(
                text="generated",
                usage_metadata=SimpleNamespace(
                    prompt_token_count=2,
                    candidates_token_count=1,
                    total_token_count=3,
                ),
                finish_reason="STOP",
            )

        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=generate_content,
            )
        )
    else:
        def chat(**kwargs):
            calls.append(kwargs)
            return SimpleNamespace(
                message=SimpleNamespace(content="generated"),
                prompt_eval_count=2,
                eval_count=1,
                done_reason="stop",
            )

        client = SimpleNamespace(
            chat=chat,
        )

    monkeypatch.setattr(provider, "_client", lambda: client)
    response = provider.generate("system", "user")

    assert isinstance(response, LLMResponse)
    assert calls
    assert response.content == "generated"
    assert response.provider == provider_name
    assert response.model == "test-model"
    assert response.usage.total_tokens == 3


@pytest.mark.parametrize(
    "provider_name",
    ["openai", "gemini", "groq", "ollama"],
)
def test_provider_empty_response(monkeypatch, provider_name) -> None:
    settings = Settings(
        _env_file=None,
        llm_provider=provider_name,
        llm_api_key="key" if provider_name != "ollama" else None,
        llm_model="test-model",
    )
    provider = get_llm_provider(settings)

    if provider_name in {"openai", "groq"}:
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **kwargs: SimpleNamespace(
                        choices=[
                            SimpleNamespace(
                                message=SimpleNamespace(content=""),
                                finish_reason="stop",
                            )
                        ]
                    )
                )
            )
        )
    elif provider_name == "gemini":
        monkeypatch.setattr(
            provider,
            "types_module",
            SimpleNamespace(
                GenerateContentConfig=lambda **kwargs: kwargs,
            ),
        )
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: SimpleNamespace(text="")
            )
        )
    else:
        client = SimpleNamespace(
            chat=lambda **kwargs: SimpleNamespace(
                message=SimpleNamespace(content="")
            )
        )

    monkeypatch.setattr(provider, "_client", lambda: client)
    with pytest.raises(LLMEmptyResponseError):
        provider.generate("system", "user")


def test_provider_client_configuration() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="openai",
        llm_api_key="key",
        llm_model="model",
        llm_timeout_seconds=12.5,
        llm_max_retries=4,
    )
    openai_calls = {}
    OpenAIProvider(
        settings.llm_config,
        client_factory=lambda **kwargs: openai_calls.update(kwargs),
    )._client()
    assert openai_calls["timeout"] == 12.5
    assert openai_calls["max_retries"] == 4

    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key="key",
        llm_model="model",
        llm_timeout_seconds=12.5,
        llm_max_retries=4,
    )
    groq_calls = {}
    GroqProvider(
        settings.llm_config,
        client_factory=lambda **kwargs: groq_calls.update(kwargs),
    )._client()
    assert groq_calls["timeout"] == 12.5
    assert groq_calls["max_retries"] == 4


def test_groq_unknown_url_is_not_reported_as_model_not_found() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key="key",
        llm_model="model",
    )
    provider = GroqProvider(settings.llm_config)
    error = RuntimeError(
        "Unknown request URL: POST /openai/v1/openai/v1/chat/completions"
    )
    error.status_code = 404

    with pytest.raises(Exception) as raised:
        provider._translate(error)

    assert raised.value.code == "LLM_PROVIDER_UNAVAILABLE"

    settings = Settings(
        _env_file=None,
        llm_provider="gemini",
        llm_api_key="key",
        llm_model="model",
        llm_timeout_seconds=12.5,
        llm_max_retries=4,
    )
    gemini_calls = {}
    types_module = SimpleNamespace(
        HttpOptions=lambda **kwargs: kwargs,
        HttpRetryOptions=lambda **kwargs: kwargs,
    )
    GeminiProvider(
        settings.llm_config,
        client_factory=lambda **kwargs: gemini_calls.update(kwargs),
        types_module=types_module,
    )._client()
    assert gemini_calls["http_options"]["timeout"] == 12500
    assert gemini_calls["http_options"]["retry_options"]["attempts"] == 5

    settings = Settings(
        _env_file=None,
        llm_provider="ollama",
        llm_model="model",
        llm_timeout_seconds=12.5,
        llm_max_retries=4,
    )
    ollama_calls = {}
    httpx_module = SimpleNamespace(
        HTTPTransport=lambda **kwargs: kwargs,
    )
    OllamaProvider(
        settings.llm_config,
        client_factory=lambda **kwargs: ollama_calls.update(kwargs),
        httpx_module=httpx_module,
    )._client()
    assert ollama_calls["timeout"] == 12.5
    assert ollama_calls["transport"]["retries"] == 4


def test_ollama_model_tags_match_only_the_default_latest_variant(
    monkeypatch,
) -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="ollama",
        llm_model="llama3.1",
    )
    provider = OllamaProvider(settings.llm_config)
    monkeypatch.setattr(
        provider,
        "_client",
        lambda: SimpleNamespace(
            list=lambda: SimpleNamespace(
                models=[
                    SimpleNamespace(model="llama3.1:latest"),
                    SimpleNamespace(model="llama3.1:8b"),
                ]
            )
        ),
    )
    assert provider.health_check()["model_available"] is True

    settings = Settings(
        _env_file=None,
        llm_provider="ollama",
        llm_model="llama3.1:70b",
    )
    provider = OllamaProvider(settings.llm_config)
    monkeypatch.setattr(
        provider,
        "_client",
        lambda: SimpleNamespace(
            list=lambda: SimpleNamespace(
                models=[
                    SimpleNamespace(model="llama3.1:latest"),
                    SimpleNamespace(model="llama3.1:8b"),
                ]
            )
        ),
    )
    assert provider.health_check()["model_available"] is False
