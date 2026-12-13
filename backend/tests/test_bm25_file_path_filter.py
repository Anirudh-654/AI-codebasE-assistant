from app.ingestion.repository_pipeline import process_repository
from app.vector_store.bm25_search import BM25CodeSearch

repository_data = process_repository("test_repository")

searcher = BM25CodeSearch(repository_data["chunks"])

results = searcher.search(
    query="Where is addition implemented?",
    limit=5,
    file_path=r"test_repository\calculator.py"
)

print("\n========== BM25 FILE PATH FILTER ==========")

for result in results:
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Score:", result["bm25_score"])

print("\nTotal results:", len(results))