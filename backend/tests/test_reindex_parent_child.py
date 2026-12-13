
from app.ingestion.repository_pipeline import process_repository
from app.embeddings.embedding_model import generate_chunk_embeddings
from app.vector_store.qdrant_store import store_embeddings

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

print("\nGenerating embeddings...")

embeddings = generate_chunk_embeddings(chunks)

print("\nStoring updated chunks in Qdrant...")

store_embeddings(chunks, embeddings)

print("\nTotal chunks indexed:", len(chunks))
