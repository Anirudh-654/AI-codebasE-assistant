
from pprint import pprint

from app.graph.unified_graph import build_unified_graph


# --------------------------------------------------
# 1. Sample file-level dependency graph
# --------------------------------------------------

dependency_graph = {
    "edges": [
        {
            "source_file": "app.py",
            "target_file": "math_utils.py",
            "module": "math_utils"
        }
    ]
}


# --------------------------------------------------
# 2. Sample function-level call graph
# --------------------------------------------------

function_call_graph = {
    "edges": [
        {
            "source_chunk_id": "chunk_1",
            "source_file": "app.py",
            "source_name": "multiply",
            "target_chunk_id": "chunk_2",
            "target_file": "math_utils.py",
            "target_name": "calculate"
        }
    ]
}


# --------------------------------------------------
# 3. Sample code chunks
# --------------------------------------------------

chunks = [
    {
        "chunk_id": "chunk_1",
        "file_path": "app.py",
        "name": "multiply",
        "type": "function"
    },
    {
        "chunk_id": "chunk_2",
        "file_path": "math_utils.py",
        "name": "calculate",
        "type": "function"
    }
]


# --------------------------------------------------
# 4. Build unified graph
# --------------------------------------------------

unified_graph = build_unified_graph(
    dependency_graph=dependency_graph,
    function_call_graph=function_call_graph,
    chunks=chunks
)


# --------------------------------------------------
# 5. Display unified graph
# --------------------------------------------------

print("Unified Graph:")
pprint(unified_graph)


# --------------------------------------------------
# 6. Display graph statistics
# --------------------------------------------------

print("\nGraph Statistics")
print("----------------")

print(
    "File dependencies:",
    unified_graph["total_file_edges"]
)

print(
    "Function calls:",
    unified_graph["total_function_edges"]
)

print(
    "Total files:",
    unified_graph["total_files"]
)


# --------------------------------------------------
# 7. Display file-to-chunk mapping
# --------------------------------------------------

print("\nFile-to-Chunk Mapping")
print("---------------------")

pprint(unified_graph["file_to_chunks"])
