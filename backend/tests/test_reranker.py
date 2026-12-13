
from app.embeddings.reranker import rerank_results


query = "Which function adds two numbers?"

test_results = [
    {
        "name": "multiply",
        "type": "function",
        "file_path": "utils.js",
        "code": "def multiply(a, b): return a * b"
    },
    {
        "name": "add",
        "type": "function",
        "file_path": "calculator.py",
        "code": "def add(a, b): return a + b"
    },
    {
        "name": "subtract",
        "type": "function",
        "file_path": "calculator.py",
        "code": "def subtract(a, b): return a - b"
    }
]

results = rerank_results(
    query=query,
    results=test_results,
    limit=3
)

print("\n========== CROSS-ENCODER RESULTS ==========")

for rank, result in enumerate(results, start=1):
    print("\nRank:", rank)
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Relevance score:", round(result["reranker_score"], 4))
    print("Code:", result["code"])
