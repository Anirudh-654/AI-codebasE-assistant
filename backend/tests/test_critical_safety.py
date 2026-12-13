from pathlib import Path
import pytest

from app.ingestion.file_reader import read_repository_files
from app.ingestion.file_scanner import scan_repository
from app.rag.generator import _extractive_fallback
from app.services.repository_service import (
    RepositoryNotFoundError,
    _store_path,
)
from app.vector_store import qdrant_store


def test_vector_ids_include_repository_id(monkeypatch) -> None:
    captured_ids = []

    class FakeClient:
        def upsert(self, *, collection_name, points) -> None:
            captured_ids.append(points[0].id)

    monkeypatch.setattr(qdrant_store, "client", FakeClient())
    chunk = {
        "chunk_id": "chunk_1",
        "file_path": "app.py",
        "language": "python",
        "type": "function",
        "name": "run",
        "parent_id": None,
        "start_line": 1,
        "end_line": 3,
        "code": "def run():\n    pass",
    }

    qdrant_store.store_embeddings([chunk], [[0.1] * 384], "repo-a")
    qdrant_store.store_embeddings([chunk], [[0.1] * 384], "repo-b")

    assert captured_ids[0] != captured_ids[1]


def test_scanner_enforces_file_count(tmp_path: Path) -> None:
    (tmp_path / "one.py").write_text("x = 1", encoding="utf-8")
    (tmp_path / "two.py").write_text("y = 2", encoding="utf-8")

    with pytest.raises(ValueError, match="maximum file count"):
        scan_repository(str(tmp_path), max_files=1)


def test_scanner_rejects_symlink_escape(tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside.py"
    outside.write_text("outside", encoding="utf-8")
    (tmp_path / "escape.py").symlink_to(outside)

    assert scan_repository(str(tmp_path)) == []


def test_reader_enforces_file_size(tmp_path: Path) -> None:
    file_path = tmp_path / "large.py"
    file_path.write_text("x = 1", encoding="utf-8")

    assert read_repository_files([file_path], max_file_bytes=2) == []


def test_repository_id_cannot_escape_storage() -> None:
    with pytest.raises(RepositoryNotFoundError):
        _store_path("../../outside")


def test_extractive_fallback_uses_retrieved_source() -> None:
    answer = _extractive_fallback(
        "How does authentication work?",
        [{
            "file_path": "auth.py",
            "start_line": 10,
            "end_line": 14,
            "code": "def authenticate(user):\n    return user.is_valid",
        }],
    )

    assert "auth.py:10-14" in answer
    assert "authenticate" in answer
    assert "is_valid" in answer
