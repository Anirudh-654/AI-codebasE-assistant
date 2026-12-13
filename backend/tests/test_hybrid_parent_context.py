from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search

repository_data = process_repository("test_repository")
chunks = repository_data["chunks"]

query = "Find the verify_token method that validates a token"

print("\n========== NORMAL HYBRID SEARCH ==========")

normal_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=10
)

for result in normal_results:
    print(
        result["name"],
        "|",
        result["type"],
        "|",
        result["chunk_id"]
    )

print("\n========== WITH PARENT CONTEXT ==========")

expanded_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=10,
    include_parent_context=True
)

for result in expanded_results:
    print(
        result["name"],
        "|",
        result["type"],
        "|",
        result["chunk_id"]
    )

print("\nNormal result count:", len(normal_results))
print("Expanded result count:", len(expanded_results))