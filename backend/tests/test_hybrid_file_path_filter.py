
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

results = hybrid_search(
    query="Where is addition implemented?",
    chunks=chunks,
    limit=5,
    file_path=r"test_repository\calculator.py"
)

print("\n========== HYBRID FILE PATH FILTER ==========")

for result in results:
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("RRF Score:", result["rrf_score"])

print("\nTotal results:", len(results))
