
from app.ingestion.repository_pipeline import process_repository

from app.embeddings.embedding_model import (
    generate_chunk_embeddings
)

from app.vector_store.qdrant_store import (
    create_collection,
    store_embeddings,
    client,
    COLLECTION_NAME
)


# Step 1: Process repository
result = process_repository("test_repository")

chunks = result["chunks"]

print("\nTotal chunks:", len(chunks))


# Step 2: Generate embeddings
embeddings = generate_chunk_embeddings(chunks)

print("Total embeddings:", len(embeddings))

if embeddings:
    print("Vector dimensions:", len(embeddings[0]))


# Step 3: Create Qdrant collection
create_collection()


# Step 4: Store embeddings
store_embeddings(chunks, embeddings)


# Step 5: Verify stored points
collection_info = client.get_collection(COLLECTION_NAME)

print("\n========== QDRANT STORAGE RESULT ==========")

print("Total points stored:", collection_info.points_count)
