
from app.ingestion.repository_pipeline import process_repository
from app.embeddings.embedding_model import generate_chunk_embeddings
from app.vector_store.qdrant_store import store_embeddings

# Process the updated repository
repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

print("\n========== GENERATING EMBEDDINGS ==========")

embeddings = generate_chunk_embeddings(chunks)

print("Chunks:", len(chunks))
print("Embeddings:", len(embeddings))

# Store the new embeddings in Qdrant
store_embeddings(chunks, embeddings)

print("\nRepository successfully indexed!")
