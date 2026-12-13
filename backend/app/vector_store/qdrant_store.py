
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    FilterSelector,
)
from app.config import get_settings


# Connect to local Qdrant
client = QdrantClient(
    url=get_settings().qdrant_url
)

COLLECTION_NAME = "code_chunks"

VECTOR_SIZE = 384


def create_collection():

    # Check whether collection already exists
    collections = client.get_collections().collections

    existing_names = [
        collection.name for collection in collections
    ]

    if COLLECTION_NAME in existing_names:
        print(f"Collection '{COLLECTION_NAME}' already exists.")
        return

    # Create a new vector collection
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=VECTOR_SIZE,
            distance=Distance.COSINE
        )
    )

    print(f"Collection '{COLLECTION_NAME}' created successfully.")


def list_collections():

    collections = client.get_collections().collections

    for collection in collections:
        print("Collection:", collection.name)


def store_embeddings(
    chunks: list[dict],
    embeddings: list[list[float]],
    repository_id: str | None = None
):

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks must match number of embeddings"
        )

    points = []

    for chunk, embedding in zip(chunks, embeddings):

        # Repository isolation is part of the point identity. Otherwise equal
        # chunk IDs from different repositories overwrite each other.
        point_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"{repository_id}:{chunk['chunk_id']}"
            )
        )

        point = PointStruct(
            id=point_id,
            vector=embedding,
            payload={
                "repository_id": repository_id,
                "chunk_id": chunk["chunk_id"],
                "file_path": chunk["file_path"],
                "language": chunk["language"],
                "type": chunk["type"],
                "name": chunk["name"],
                "parent_id": chunk["parent_id"],
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"],
                "code": chunk["code"]
            }
        )

        points.append(point)

    # Insert or update points in Qdrant
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    print(
        f"Successfully stored {len(points)} code chunks."
    )


def delete_repository_embeddings(repository_id: str) -> None:
    """Remove vectors for one repository while retaining all other indexes."""
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=FilterSelector(
            filter=Filter(
                must=[FieldCondition(
                    key="repository_id",
                    match=MatchValue(value=repository_id),
                )]
            )
        ),
    )
