from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.api import RepositoryCreate, RepositorySummary, SourceResponse
from app.services.repository_service import (
    RepositoryNotFoundError,
    delete_repository,
    get_repository,
    get_chat_history,
    index_repository,
    list_repositories,
    reindex_repository,
    search_repository,
    summary,
)

router = APIRouter(prefix="/repositories", tags=["repositories"])


@router.get("", response_model=list[RepositorySummary])
def repositories() -> list[dict]:
    return [summary(record) for record in list_repositories()]


@router.post("", response_model=RepositorySummary, status_code=status.HTTP_201_CREATED)
def create_repository(request: RepositoryCreate) -> dict:
    # Synchronous indexing keeps the MVP portable; the returned status is ready or failed.
    record = index_repository(str(request.url))
    return summary(record)


@router.post("/{repository_id}/reindex", response_model=RepositorySummary)
def reindex(repository_id: str) -> dict:
    try:
        return summary(reindex_repository(repository_id))
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")


@router.get("/{repository_id}", response_model=RepositorySummary)
def repository(repository_id: str) -> dict:
    try:
        return summary(get_repository(repository_id))
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")


@router.delete("/{repository_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_repository(repository_id: str) -> None:
    try:
        delete_repository(repository_id)
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")


@router.get("/{repository_id}/sources", response_model=list[SourceResponse])
def sources(repository_id: str, file_path: str | None = None) -> list[dict]:
    try:
        record = get_repository(repository_id)
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")
    if record.get("status") != "ready":
        raise HTTPException(status_code=409, detail="Repository is not ready")

    chunks = record["data"]["chunks"]
    if file_path:
        chunks = [chunk for chunk in chunks if chunk["file_path"] == file_path]
    return [
        {key: chunk[key] for key in ("file_path", "start_line", "end_line", "name", "code")}
        for chunk in chunks
    ]


@router.get("/{repository_id}/search", response_model=list[SourceResponse])
def search(
    repository_id: str,
    q: str = Query(min_length=2, max_length=200),
    limit: int = Query(default=50, ge=1, le=100),
) -> list[dict]:
    try:
        return search_repository(repository_id, q, limit)
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.get("/{repository_id}/architecture")
def architecture(repository_id: str) -> dict:
    try:
        record = get_repository(repository_id)
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")
    if record.get("status") != "ready":
        raise HTTPException(status_code=409, detail="Repository is not ready")

    dependency_graph = record["data"]["dependency_graph"]
    function_graph = record.get("function_call_graph", {"edges": []})
    return {
        "dependency_edges": dependency_graph["edges"],
        "function_edges": function_graph["edges"],
        "total_files": record["total_files"],
        "total_imports": dependency_graph["total_edges"],
        "total_function_calls": function_graph.get("total_edges", 0),
    }


@router.get("/{repository_id}/history")
def history(repository_id: str) -> list[dict]:
    try:
        return get_chat_history(repository_id)
    except RepositoryNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found")
