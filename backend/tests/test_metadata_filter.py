
from app.vector_store.semantic_search import search_code

query = "Where is the addition of two numbers implemented?"

results = search_code(
    query=query,
    limit=5,
    language="python"
)

print("\n========== PYTHON ONLY RESULTS ==========")

for result in results:

    print("\nFile:", result["file_path"])
    print("Language:", result["language"])
    print("Name:", result["name"])
    print("Similarity:", round(result["score"], 4))
    print("Code:")
    print(result["code"])
