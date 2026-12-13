from app.services import repository_service


def test_search_repository_uses_repository_cache(monkeypatch) -> None:
    record = {
        "status": "ready",
        "data": {
            "chunks": [{
                "file_path": "auth.py",
                "start_line": 1,
                "end_line": 3,
                "name": "authenticate",
                "code": "def authenticate(): pass",
            }],
        },
    }
    monkeypatch.setattr(
        repository_service,
        "get_repository",
        lambda _repository_id: record,
    )

    class FakeSearch:
        def search(self, query, limit):
            assert query == "authenticate"
            assert limit == 20
            return record["data"]["chunks"]

    monkeypatch.setattr(
        repository_service,
        "get_cached_bm25_searcher",
        lambda *_args: FakeSearch(),
    )

    results = repository_service.search_repository(
        "repo",
        "authenticate",
        limit=20,
    )

    assert results[0]["file_path"] == "auth.py"


def test_reindex_repository_preserves_url_and_removes_old(monkeypatch) -> None:
    calls = []
    monkeypatch.setattr(
        repository_service,
        "get_repository",
        lambda _repository_id: {"url": "https://github.com/org/repo"},
    )
    monkeypatch.setattr(
        repository_service,
        "index_repository",
        lambda url: calls.append(url) or {
            "id": "new-id",
            "url": url,
            "status": "ready",
        },
    )
    monkeypatch.setattr(
        repository_service,
        "delete_repository",
        lambda repository_id: calls.append(repository_id),
    )

    result = repository_service.reindex_repository("old-id")

    assert result["id"] == "new-id"
    assert calls == [
        "https://github.com/org/repo",
        "old-id",
    ]
