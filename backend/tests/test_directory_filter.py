
from app.vector_store.semantic_search import search_code

results = search_code(
    query="Where is addition and multiplication implemented?",
    limit=5,
    directory_path="test_repository"
)

print("\n========== DIRECTORY FILTER TEST ==========")

for result in results:
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Score:", result["score"])

print("\nTotal results:", len(results))
