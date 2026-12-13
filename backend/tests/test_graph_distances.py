
from app.graph.unified_traversal import get_chunk_graph_distances

unified_graph = {
    "file_to_chunks": {
        "file_a.py": ["chunk_A"],
        "file_b.py": ["chunk_B"],
        "file_c.py": ["chunk_C"],
        "file_d.py": ["chunk_D"]
    },

    "function_adjacency": {
        "chunk_A": ["chunk_B"],
        "chunk_B": ["chunk_C"],
        "chunk_C": [],
        "chunk_D": []
    },

    "file_adjacency": {
        "file_a.py": ["file_d.py"],
        "file_b.py": ["file_c.py"],
        "file_c.py": [],
        "file_d.py": []
    }
}

distances = get_chunk_graph_distances(
    start_chunk_id="chunk_A",
    unified_graph=unified_graph,
    function_depth=2,
    file_depth=1
)

print("Graph distances:")

for chunk_id, distance in distances.items():
    print(chunk_id, ":", distance)

expected = {
    "chunk_A": 0,
    "chunk_B": 1,
    "chunk_C": 2,
    "chunk_D": 1
}

print("\nTest passed:", distances == expected)
