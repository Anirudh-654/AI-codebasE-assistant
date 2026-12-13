
from app.graph.unified_traversal import (
    get_related_files,
    get_related_chunks
)

from app.graph.unified_graph import build_unified_graph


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

function_call_graph = {
    "edges": []
}

chunks = [
    {"chunk_id": "chunk_1", "file_path": "app.py"},
    {"chunk_id": "chunk_2", "file_path": "math_utils.py"},
    {"chunk_id": "chunk_3", "file_path": "validators.py"}
]

unified_graph = build_unified_graph(
    dependency_graph,
    function_call_graph,
    chunks
)

print("Related files:")
print(
    get_related_files(
        "app.py",
        unified_graph["file_adjacency"],
        max_depth=2
    )
)

print("\nRelated chunks:")
print(
    get_related_chunks(
        "app.py",
        unified_graph,
        max_depth=2
    )
)
