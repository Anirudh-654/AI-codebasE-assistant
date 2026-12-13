
from app.vector_store.semantic_search import search_code


query = "Where is the addition of two numbers implemented?"

results = search_code(
    query=query,
    limit=5
)

print("\n========== SEMANTIC SEARCH RESULTS ==========")

print("Query:", query)

for index, result in enumerate(results, start=1):

    print(f"\nResult {index}")

    print("File:", result["file_path"])
    print("Name:", result["name"])
    print("Type:", result["type"])
    print("Similarity:", round(result["score"], 4))

    print("\nCode:")
    print(result["code"])
