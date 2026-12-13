import json
import shutil
import uuid
from datetime import UTC, datetime
from pathlib import Path

from app.config import get_settings
from app.embeddings.embedding_model import generate_chunk_embeddings
from app.graph.function_call_graph import build_function_call_graph
from app.graph.function_resolver import resolve_all_function_calls
from app.ingestion.call_extractor import extract_document_calls
from app.ingestion.clone_repo import clone_repository
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.qdrant_store import (
    create_collection,
    delete_repository_embeddings,
    store_embeddings,
)


class RepositoryNotFoundError(KeyError):
    pass


def _store_path(repository_id: str) -> Path:
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    return settings.data_dir / f"{repository_id}.json"


def _normalise_repository_data(data: dict, repo_root: str) -> dict:
    root = Path(repo_root).resolve()

    def relative(path: str) -> str:
        try:
            return Path(path).resolve().relative_to(root).as_posix()
        except ValueError:
            return str(path).replace("\\", "/")

    for collection in ("documents", "chunks", "imports"):
        for item in data.get(collection, []):
            item["file_path"] = relative(item["file_path"])
    return data


def _save(record: dict) -> None:
    _store_path(record["id"]).write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")


def get_repository(repository_id: str) -> dict:
    path = _store_path(repository_id)
    if not path.exists():
        raise RepositoryNotFoundError(repository_id)
    return json.loads(path.read_text(encoding="utf-8"))


def list_repositories() -> list[dict]:
    settings = get_settings()
    if not settings.data_dir.exists():
        return []
    records = []
    for path in settings.data_dir.glob("*.json"):
        try:
            records.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            continue
    return sorted(records, key=lambda item: item.get("indexed_at") or "", reverse=True)


def summary(record: dict) -> dict:
    return {key: record.get(key) for key in (
        "id", "name", "url", "status", "indexed_at", "total_files", "total_chunks",
        "total_imports", "total_function_calls", "error",
    )}


def get_chat_history(repository_id: str) -> list[dict]:
    return get_repository(repository_id).get("chat_history", [])


def append_chat_history(repository_id: str, question: str, response: dict) -> None:
    record = get_repository(repository_id)
    history = record.setdefault("chat_history", [])
    history.append({
        "question": question,
        "answer": response["answer"],
        "citations": response["citations"],
        "retrieval_mode": response["retrieval_mode"],
        "created_at": datetime.now(UTC).isoformat(),
    })
    # Keep storage bounded while retaining a useful conversation context.
    record["chat_history"] = history[-100:]
    _save(record)


def index_repository(repo_url: str) -> dict:
    """Clone, parse, graph, embed and persist a GitHub repository."""

    repository_id = str(uuid.uuid4())
    record = {
        "id": repository_id,
        "name": repo_url.rstrip("/").split("/")[-1].removesuffix(".git"),
        "url": repo_url,
        "status": "indexing",
        "indexed_at": None,
        "total_files": 0,
        "total_chunks": 0,
        "total_imports": 0,
        "total_function_calls": 0,
        "error": None,
    }
    _save(record)

    try:
        local_path = clone_repository(repo_url, repository_id=repository_id)
        data = _normalise_repository_data(process_repository(local_path), local_path)
        calls = extract_document_calls(data["documents"])
        resolved_calls = resolve_all_function_calls(calls, data["chunks"], data["imports"])
        function_call_graph = build_function_call_graph(resolved_calls, data["chunks"])

        create_collection()
        embeddings = generate_chunk_embeddings(data["chunks"])
        store_embeddings(data["chunks"], embeddings, repository_id=repository_id)

        record.update({
            "status": "ready",
            "indexed_at": datetime.now(UTC).isoformat(),
            "total_files": data["total_files"],
            "total_chunks": data["total_chunks"],
            "total_imports": data["total_imports"],
            "total_function_calls": function_call_graph["total_edges"],
            "data": data,
            "function_call_graph": function_call_graph,
            "chat_history": [],
        })
    except Exception as error:
        record.update({"status": "failed", "error": str(error)})

    _save(record)
    return record


def delete_repository(repository_id: str) -> None:
    record = get_repository(repository_id)
    path = _store_path(repository_id)
    if path.exists():
        path.unlink()

    try:
        delete_repository_embeddings(repository_id)
    except Exception:
        # Local records are still removable if the vector service is offline.
        pass

    repository_path = record.get("data", {}).get("repository_path")
    if repository_path:
        target = Path(repository_path).resolve()
        allowed_root = get_settings().repository_dir.resolve()
        if allowed_root in target.parents:
            shutil.rmtree(target, ignore_errors=True)
