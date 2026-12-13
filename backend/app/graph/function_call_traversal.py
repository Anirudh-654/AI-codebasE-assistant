
from collections import deque


def get_called_functions(
    start_chunk_id: str,
    adjacency_list: dict,
    max_depth: int = 1
) -> list[str]:
    """
    Find functions called directly or indirectly by a function.

    max_depth=1: Direct calls only.
    max_depth=2: Direct calls and their calls.
    """

    if max_depth < 0:
        raise ValueError("max_depth cannot be negative")

    visited = {start_chunk_id}
    related_functions = []

    queue = deque([
        (start_chunk_id, 0)
    ])

    while queue:

        current_chunk, depth = queue.popleft()

        if depth >= max_depth:
            continue

        neighbors = adjacency_list.get(
            current_chunk, []
        )

        for neighbor in neighbors:

            if neighbor in visited:
                continue

            visited.add(neighbor)
            related_functions.append(neighbor)

            queue.append((
                neighbor,
                depth + 1
            ))

    return related_functions
