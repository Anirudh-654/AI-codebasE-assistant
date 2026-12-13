
from app.vector_store.semantic_search import search_code

query = "Where is the addition of two numbers implemented?"

results = search_code(
    query=query,
    limit=5,
    language="python",
    chunk_type="function"
)

print("\n========== PYTHON FUNCTIONS ONLY ==========")

for result in results:

    print("\nFile:", result["file_path"])
    print("Language:", result["language"])
    print("Type:", result["type"])
    print("Name:", result["name"])
    print("Similarity:", round(result["score"], 4))
    print("Code:")
    print(result["code"])
