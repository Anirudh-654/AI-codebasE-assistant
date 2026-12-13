from app.ingestion.repository_pipeline import process_repository
from app.retrieval.parent_child import (
    build_parent_lookup,
    expand_with_parent_context
)

repository_data = process_repository("test_repository")
chunks = repository_data["chunks"]

# Find only the verify_token method
method = next(
    chunk for chunk in chunks
    if chunk["name"] == "verify_token"
)

# Simulate retrieval returning only this method
retrieved_chunks = [method]

parent_lookup = build_parent_lookup(chunks)

expanded_chunks = expand_with_parent_context(
    retrieved_chunks,
    parent_lookup
)

print("\nBefore expansion:")
for chunk in retrieved_chunks:
    print(chunk["name"], chunk["type"])

print("\nAfter expansion:")
for chunk in expanded_chunks:
    print(chunk["name"], chunk["type"])

print("\nOriginal count:", len(retrieved_chunks))
print("Expanded count:", len(expanded_chunks))