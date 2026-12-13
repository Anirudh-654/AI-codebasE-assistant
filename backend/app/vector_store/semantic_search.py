
from pathlib import Path

from app.embeddings.embedding_model import generate_embedding

from qdrant_client.models import Filter, FieldCondition, MatchValue

from app.vector_store.qdrant_store import (
    client,
    COLLECTION_NAME
)


def search_code(
    query: str,
    limit: int = 5,
    language: str = None,
    chunk_type: str = None,
    file_path: str = None,
    directory_path: str = None,
    repository_id: str = None
) -> list[dict]:

    # Step 1: Generate query embedding
    query_embedding = generate_embedding(query)

    # Step 2: Build metadata filters
    conditions = []

    if repository_id:
        conditions.append(
            FieldCondition(
                key="repository_id",
                match=MatchValue(value=repository_id)
            )
        )

    if language:
        conditions.append(
            FieldCondition(
                key="language",
                match=MatchValue(value=language)
            )
        )

    if chunk_type:
        conditions.append(
            FieldCondition(
                key="type",
                match=MatchValue(value=chunk_type)
            )
        )

    # Exact file-path filtering
    if file_path:
        conditions.append(
            FieldCondition(
                key="file_path",
                match=MatchValue(value=file_path)
            )
        )

    query_filter = (
        Filter(must=conditions)
        if conditions
        else None
    )

    # Step 3: Search Qdrant
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        query_filter=query_filter,
        limit=limit if not directory_path else 1000,
        with_payload=True
    ).points

    # Step 4: Format results and apply directory filtering
    search_results = []

    if directory_path:
        target_directory = Path(directory_path)

    for result in results:

        result_path = Path(result.payload["file_path"])

        # Check whether the file belongs to the requested directory.
        if directory_path:
            try:
                result_path.relative_to(target_directory)
            except ValueError:
                continue

        search_results.append({
            "chunk_id": result.payload["chunk_id"],
            "file_path": result.payload["file_path"],
            "language": result.payload["language"],
            "type": result.payload["type"],
            "name": result.payload["name"],
            "code": result.payload["code"],
            "start_line": result.payload["start_line"],
            "end_line": result.payload["end_line"],
            "score": result.score
        })

        if len(search_results) >= limit:
            break

    return search_results
