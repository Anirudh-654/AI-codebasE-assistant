from types import SimpleNamespace

import pytest

from app.config import Settings
from app.llm.exceptions import LLMEmptyResponseError
from app.llm.factory import get_llm_provider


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

    if provider_name in {"openai", "groq"}:
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **kwargs: SimpleNamespace(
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
                )
            )
        )
    elif provider_name == "gemini":
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=lambda **kwargs: SimpleNamespace(
                    text="generated",
                    usage_metadata=SimpleNamespace(
                        prompt_token_count=2,
                        candidates_token_count=1,
                        total_token_count=3,
                    ),
                    finish_reason="STOP",
                )
            )
        )
    else:
        client = SimpleNamespace(
            chat=lambda **kwargs: SimpleNamespace(
                message=SimpleNamespace(content="generated"),
                prompt_eval_count=2,
                eval_count=1,
                done_reason="stop",
            )
        )

    monkeypatch.setattr(provider, "_client", lambda: client)
    response = provider.generate("system", "user")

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
