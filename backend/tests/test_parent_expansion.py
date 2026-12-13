
from app.ingestion.repository_pipeline import process_repository

from app.retrieval.parent_child import (
    build_parent_lookup,
    expand_with_parent_context
)

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

parent_lookup = build_parent_lookup(chunks)

# Simulate retrieval of two child methods.
retrieved_chunks = [
    chunk for chunk in chunks
    if chunk["name"] in ["login", "verify_token"]
]

expanded_chunks = expand_with_parent_context(
    retrieved_chunks,
    parent_lookup
)

print("\n========== PARENT CONTEXT EXPANSION ==========")

for chunk in expanded_chunks:
    print(
        "Name:", chunk["name"],
        "| Type:", chunk["type"],
        "| ID:", chunk["chunk_id"]
    )

print("\nOriginal chunks:", len(retrieved_chunks))
print("Expanded chunks:", len(expanded_chunks))
