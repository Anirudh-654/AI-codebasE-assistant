
from app.vector_store.hybrid_search import hybrid_search


# --------------------------------------------------
# 1. Sample repository chunks
# --------------------------------------------------

chunks = [
    {
        "chunk_id": "chunk_1",
        "file_path": "app.py",
        "language": "python",
        "type": "function",
        "name": "multiply",
        "parent_id": None,
        "start_line": 1,
        "end_line": 3,
        "code": """
def multiply(a, b):
    return calculate(a, b)
"""
    },
    {
        "chunk_id": "chunk_2",
        "file_path": "math_utils.py",
        "language": "python",
        "type": "function",
        "name": "calculate",
        "parent_id": None,
        "start_line": 1,
        "end_line": 3,
        "code": """
def calculate(a, b):
    return validate(a * b)
"""
    },
    {
        "chunk_id": "chunk_3",
        "file_path": "validators.py",
        "language": "python",
        "type": "function",
        "name": "validate",
        "parent_id": None,
        "start_line": 1,
        "end_line": 3,
        "code": """
def validate(value):
    return value >= 0
"""
    }
]


# --------------------------------------------------
# 2. File-level dependency graph
# --------------------------------------------------

dependency_graph = {
    "edges": [
        {
            "source_file": "app.py",
            "target_file": "math_utils.py",
            "module": "math_utils"
        },
        {
            "source_file": "math_utils.py",
            "target_file": "validators.py",
            "module": "validators"
        }
    ]
}


# --------------------------------------------------
# 3. Function-level call graph
# --------------------------------------------------

function_call_graph = {
    "edges": [
        {
            "source_chunk_id": "chunk_1",
            "target_chunk_id": "chunk_2"
        },
        {
            "source_chunk_id": "chunk_2",
            "target_chunk_id": "chunk_3"
        }
    ]
}


# --------------------------------------------------
# 4. Run unified GraphRAG
# --------------------------------------------------


from app.vector_store.hybrid_search import expand_results_with_graph

# Use only chunk_1 as the initial retrieval result.
initial_results = [
    {
        **chunks[0],
        "rrf_score": 1.0
    }
]

results = expand_results_with_graph(
    query="How does multiply calculate and validate the product?",
    results=initial_results,
    chunks=chunks,
    dependency_graph=dependency_graph,
    function_call_graph=function_call_graph,
    max_depth=2,
    similarity_threshold=0.0,
    graph_limit=5,
    limit=3
)

# Display results
print("\nGraphRAG Distance Ranking")
print("=========================")

for result in results:

    print("\nChunk:", result["chunk_id"])
    print("Function:", result["name"])

    print("Semantic similarity:",
          result.get("semantic_similarity"))

    print("Normalized RRF:",
          result.get("normalized_rrf_score"))

    print("Graph distance:",
          result.get("graph_distance"))

    print("Graph proximity:",
          result.get("graph_proximity_score"))

    print("Combined score:",
          result.get("combined_graph_score"))

print("\nTotal retrieved chunks:", len(results))
