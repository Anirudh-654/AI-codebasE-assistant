
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.bm25_search import BM25CodeSearch

repository_data = process_repository("test_repository")

searcher = BM25CodeSearch(repository_data["chunks"])

results = searcher.search(
    query="Find application components and authentication logic",
    limit=20,
    directory_path=r"test_repository\src\components"
)

print("\n========== BM25 DIRECTORY FILTER ==========")

for result in results:
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Score:", result["bm25_score"])

print("\nTotal results:", len(results))
