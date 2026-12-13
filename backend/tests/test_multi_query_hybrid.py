
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import multi_query_hybrid_search


REPO_PATH = "test_repository"

# Process repository
repository_data = process_repository(REPO_PATH)

chunks = repository_data["chunks"]

# Test query
query = "Where is the addition of two numbers implemented?"

print("\n========== MULTI-QUERY HYBRID SEARCH ==========")

results = multi_query_hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

print("\n========== FINAL SEARCH RESULTS ==========")

for index, result in enumerate(results, start=1):
    print(f"\nRank: {index}")
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Type:", result["type"])
    print("RRF Score:", result["rrf_score"])
    print("Code:\n", result["code"])
