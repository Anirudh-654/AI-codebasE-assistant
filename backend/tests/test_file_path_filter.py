
from app.vector_store.semantic_search import search_code

results = search_code(
    query="Where is addition of two numbers implemented?",
    limit=5,
    file_path=r"test_repository\calculator.py"
)

print("\n========== FILE PATH FILTER TEST ==========")

for result in results:
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Score:", result["score"])

print("\nTotal results:", len(results))
