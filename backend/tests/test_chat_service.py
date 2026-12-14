from app.llm.schemas import LLMResponse, TokenUsage
from app.services import chat_service


def test_chat_must_call_llm(monkeypatch) -> None:
    calls = {}
    chunk = {
        "file_path": "backend/app.py",
        "start_line": 1,
        "end_line": 5,
        "name": "main",
        "chunk_id": "chunk-1",
        "code": "def main(): pass",
    }

    monkeypatch.setattr(
        chat_service,
        "get_repository",
        lambda repository_id: {
            "status": "ready",
            "data": {
                "chunks": [chunk],
                "dependency_graph": {},
            },
            "function_call_graph": {},
        },
    )
    monkeypatch.setattr(
        chat_service,
        "hybrid_search",
        lambda **kwargs: [chunk],
    )
    monkeypatch.setattr(
        chat_service,
        "get_chat_history",
        lambda repository_id: [],
    )
    monkeypatch.setattr(
        chat_service,
        "append_chat_history",
        lambda repository_id, question, response: None,
    )

    def fake_generate(question, chunks, history=None):
        calls["question"] = question
        calls["chunks"] = chunks
        calls["history"] = history
        return LLMResponse(
            content="Unique generated answer",
            provider="groq",
            model="test-model",
            usage=TokenUsage(),
        )

    monkeypatch.setattr(chat_service, "generate_answer", fake_generate)

    response = chat_service.answer_question("repo", "How does it work?")

    assert calls["question"] == "How does it work?"
    assert calls["chunks"] == [chunk]
    assert response["answer"] == "Unique generated answer"
    assert response["provider"] == "groq"
    assert response["model"] == "test-model"
    assert response["generation_status"] == "success"
    assert response["citations"][0]["file_path"] == "backend/app.py"
