"""Fast API contract checks that do not require an embedding model or Qdrant."""

from fastapi.testclient import TestClient

from app.main import app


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
