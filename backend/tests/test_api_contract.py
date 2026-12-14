"""Fast API contract checks that do not require an embedding model or Qdrant."""

from fastapi.testclient import TestClient
import pytest

from app.config import Settings
from app.llm.exceptions import (
    LLMAuthenticationError,
    LLMConnectionError,
    LLMModelNotFoundError,
    LLMRateLimitError,
    LLMTimeoutError,
)
from app.main import app
from app.routes import chat as chat_route
from app.routes import health as health_route


def test_health_endpoint_is_available():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert isinstance(body["llm_configured"], bool)
    assert isinstance(body["provider"], str)
    assert body["model"] is None or isinstance(body["model"], str)


def test_unknown_repository_returns_not_found():
    response = TestClient(app).get("/repositories/not-a-repository")
    assert response.status_code == 404


def test_llm_health_endpoint_does_not_claim_connectivity(monkeypatch):
    monkeypatch.setattr(
        health_route,
        "get_settings",
        lambda: Settings(_env_file=None),
    )
    response = TestClient(app).get("/api/health/llm")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["provider"], str)
    assert isinstance(body["configured"], bool)
    assert body["connected"] is False
    assert body["model_available"] is False
    assert body["generation_enabled"] is True


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (LLMAuthenticationError("bad key"), 401),
        (LLMRateLimitError("limited"), 429),
        (LLMTimeoutError("timed out"), 504),
        (LLMModelNotFoundError("missing model"), 404),
        (LLMConnectionError("offline"), 503),
    ],
)
def test_provider_failures_return_structured_errors(
    monkeypatch,
    error,
    status,
) -> None:
    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(chat_route, "answer_question", fail)
    response = TestClient(app).post(
        "/chat",
        json={"repository_id": "repo", "question": "How does it work?"},
    )

    assert response.status_code == status
    body = response.json()["detail"]
    assert body["success"] is False
    assert body["error"]["code"] == error.code
    assert body["generation"]["status"] == "failed"
    assert body["generation"]["provider"]
