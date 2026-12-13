
from app.graph.function_call_traversal import get_called_functions


# Example function-call graph:
#
# multiply -> calculate -> validate
#                     -> log_result
# multiply -> format_result

adjacency_list = {
    "chunk_1": ["chunk_2", "chunk_5"],
    "chunk_2": ["chunk_3", "chunk_4"],
    "chunk_3": [],
    "chunk_4": [],
    "chunk_5": []
}

print("Depth 1:")
print(
    get_called_functions(
        "chunk_1",
        adjacency_list,
        max_depth=1
    )
)

print("\nDepth 2:")
print(
    get_called_functions(
        "chunk_1",
        adjacency_list,
        max_depth=2
    )
)

print("\nDepth 3:")
print(
    get_called_functions(
        "chunk_1",
        adjacency_list,
        max_depth=3
    )
)

