
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import rewritten_hybrid_search

repository = process_repository("test_repository")
chunks = repository["chunks"]

query = "Where is the addition of two numbers implemented?"

results = rewritten_hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

print("\n========== REWRITTEN HYBRID RESULTS ==========")

for rank, result in enumerate(results, start=1):

    print("\nRank:", rank)
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("RRF Score:", round(result["rrf_score"], 6))
    print("Code:")
    print(result["code"])
