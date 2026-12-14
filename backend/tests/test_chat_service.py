import logging
from types import SimpleNamespace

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


def test_retrieval_fallback_still_invokes_llm(monkeypatch, caplog) -> None:
    chunk = {
        "file_path": "backend/app.py",
        "start_line": 1,
        "end_line": 5,
        "name": "main",
        "chunk_id": "chunk-1",
        "code": "def main(): pass",
    }
    calls = {}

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

    def hybrid_failure(**kwargs):
        raise RuntimeError("Qdrant unavailable")

    monkeypatch.setattr(chat_service, "hybrid_search", hybrid_failure)
    monkeypatch.setattr(
        chat_service,
        "get_cached_bm25_searcher",
        lambda repository_id, chunks: SimpleNamespace(
            search=lambda question, limit: [chunk]
        ),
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
        return LLMResponse(
            content="Generated after BM25 fallback",
            provider="gemini",
            model="test-model",
            usage=TokenUsage(),
        )

    monkeypatch.setattr(chat_service, "generate_answer", fake_generate)
    caplog.set_level(logging.ERROR)

    response = chat_service.answer_question("repo", "How does it work?")

    assert calls["chunks"] == [chunk]
    assert response["answer"] == "Generated after BM25 fallback"
    assert response["retrieval_mode"] == "bm25-fallback"
    assert response["provider"] == "gemini"
    assert "Hybrid retrieval failed" in caplog.text
    assert "Qdrant unavailable" in caplog.text
