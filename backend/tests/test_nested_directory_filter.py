
from app.vector_store.semantic_search import search_code

results = search_code(
    query="Find application components and authentication logic",
    limit=20,
    directory_path=r"test_repository\src\components"
)

print("\n========== NESTED DIRECTORY FILTER ==========")

for result in results:
    print("Name:", result["name"])
    print("File:", result["file_path"])

print("\nTotal results:", len(results))
