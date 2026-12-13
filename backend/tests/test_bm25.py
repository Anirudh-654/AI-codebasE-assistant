from app.ingestion.chunking import chunk_documents
from app.vector_store.bm25_search import BM25CodeSearch


documents = [
    {
        "file_path": "test_repository/calculator.py",
        "content": """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""
    },
    {
        "file_path": "test_repository/utils.js",
        "content": """
export function multiply(a, b) {
    return a * b;
}
"""
    }
]

chunks = chunk_documents(documents)

search_engine = BM25CodeSearch(chunks)

query = "add function"

results = search_engine.search(query, limit=5)

print("\n========== BM25 SEARCH RESULTS ==========")

for result in results:
    print("\nFile:", result["file_path"])
    print("Name:", result["name"])
    print("Type:", result["type"])
    print("BM25 Score:", round(result["bm25_score"], 4))
    print("Code:")
    print(result["code"])