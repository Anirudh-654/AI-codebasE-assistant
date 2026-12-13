
from app.ingestion.repository_pipeline import process_repository
from app.embeddings.embedding_model import generate_chunk_embeddings
from app.vector_store.qdrant_store import (
    client,
    COLLECTION_NAME,
    create_collection,
    store_embeddings
)

REPOSITORY_PATH = "repositories/flask"


# 1. Process Flask repository
print("\nProcessing Flask repository...")

repository = process_repository(REPOSITORY_PATH)
chunks = repository["chunks"]

print("Chunks to index:", len(chunks))


# 2. Generate embeddings
print("\nGenerating embeddings...")

embeddings = generate_chunk_embeddings(chunks)

print("Embeddings generated:", len(embeddings))


# 3. Delete the old collection
print("\nRemoving old Qdrant collection...")

existing_collections = [
    collection.name
    for collection in client.get_collections().collections
]

if COLLECTION_NAME in existing_collections:
    client.delete_collection(
        collection_name=COLLECTION_NAME
    )
    print("Old collection deleted.")


# 4. Create a fresh collection
create_collection()


# 5. Store only Flask embeddings
store_embeddings(chunks, embeddings)


# 6. Verify
collection_info = client.get_collection(COLLECTION_NAME)

print("\n========== INDEXING SUMMARY ==========")
print("Repository: Flask")
print("Chunks indexed:", len(chunks))
print("Qdrant points:", collection_info.points_count)
print("Collection:", COLLECTION_NAME)
