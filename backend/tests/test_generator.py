import sys
from types import SimpleNamespace

from app.config import Settings
from app.rag import generator


def test_generator_uses_selected_provider(monkeypatch) -> None:
    calls = {}

    class FakeOpenAI:
        def __init__(self, api_key: str, base_url: str | None) -> None:
            calls["api_key"] = api_key
            calls["base_url"] = base_url
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=self.create)
            )

        def create(self, *, model: str, messages: list[dict], temperature: int) -> object:
            calls["model"] = model
            calls["messages"] = messages
            calls["temperature"] = temperature
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(content="Grounded answer")
                    )
                ]
            )

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeOpenAI))
    monkeypatch.setattr(
        generator,
        "get_settings",
        lambda: Settings(
            _env_file=None,
            llm_provider="groq",
            llm_api_key="groq-key",
            llm_model="groq-model",
        ),
    )

    answer, provider, note = generator.generate_answer("Question?", [])

    assert answer == "Grounded answer"
    assert provider == "groq"
    assert note is None
    assert calls["api_key"] == "groq-key"
    assert calls["base_url"] == "https://api.groq.com/openai/v1"
    assert calls["model"] == "groq-model"
    assert calls["temperature"] == 0
