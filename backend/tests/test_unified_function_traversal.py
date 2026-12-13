
from app.graph.unified_graph import build_unified_graph
from app.graph.unified_traversal import (
    get_related_chunks_from_function
)


# File-level dependencies
dependency_graph = {
    "edges": [
        {
            "source_file": "app.py",
            "target_file": "math_utils.py"
        },
        {
            "source_file": "math_utils.py",
            "target_file": "validators.py"
        }
    ]
}


# Function-level calls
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


# Repository chunks
chunks = [
    {
        "chunk_id": "chunk_1",
        "file_path": "app.py",
        "name": "multiply"
    },
    {
        "chunk_id": "chunk_2",
        "file_path": "math_utils.py",
        "name": "calculate"
    },
    {
        "chunk_id": "chunk_3",
        "file_path": "validators.py",
        "name": "validate"
    }
]


# Build unified graph
unified_graph = build_unified_graph(
    dependency_graph=dependency_graph,
    function_call_graph=function_call_graph,
    chunks=chunks
)


# Traverse from multiply()
results = get_related_chunks_from_function(
    start_chunk_id="chunk_1",
    unified_graph=unified_graph,
    function_depth=2,
    file_depth=2
)


print("Starting function: multiply (chunk_1)")

print("\nRelated chunks:")
print(results)

print("\nTotal related chunks:", len(results))
