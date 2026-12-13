
from app.graph.unified_traversal import get_related_chunks_from_function

# Function A calls Function B.
# Function B is in file_b.py.
# file_b.py depends on file_c.py.
# file_c.py contains Function C.

unified_graph = {
    "file_to_chunks": {
        "file_a.py": ["chunk_A"],
        "file_b.py": ["chunk_B"],
        "file_c.py": ["chunk_C"]
    },

    "function_adjacency": {
        "chunk_A": ["chunk_B"],
        "chunk_B": [],
        "chunk_C": []
    },

    "file_adjacency": {
        "file_a.py": ["file_b.py"],
        "file_b.py": ["file_c.py"],
        "file_c.py": []
    }
}

result = get_related_chunks_from_function(
    start_chunk_id="chunk_A",
    unified_graph=unified_graph,
    function_depth=1,
    file_depth=2
)

print("Retrieved chunks:", result)

expected = ["chunk_A", "chunk_B", "chunk_C"]

print("Expected chunks:", expected)
print("Test passed:", set(result) == set(expected))
