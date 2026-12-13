
from collections import deque

from app.graph.unified_graph import normalize_path
from app.graph.function_call_traversal import get_called_functions


def get_related_files(
    start_file: str,
    file_adjacency: dict,
    max_depth: int = 1,
    direction: str = "forward",
    reverse_file_adjacency: dict | None = None,
) -> list[str]:

    if max_depth < 0:
        raise ValueError("max_depth cannot be negative")

    start_file = normalize_path(start_file)
    if direction not in {"forward", "reverse", "both"}:
        raise ValueError("direction must be forward, reverse, or both")

    visited = {start_file}
    related_files = []

    queue = deque([(start_file, 0)])

    while queue:
        current_file, depth = queue.popleft()

        if depth >= max_depth:
            continue

        neighbors = file_adjacency.get(current_file, [])
        if direction in {"reverse", "both"}:
            reverse = (reverse_file_adjacency or {}).get(current_file, [])
            neighbors = [*neighbors, *reverse]

        for neighbor in neighbors:

            neighbor = normalize_path(neighbor)

            if neighbor in visited:
                continue

            visited.add(neighbor)
            related_files.append(neighbor)

            queue.append((neighbor, depth + 1))

    return related_files


def get_related_chunks(
    start_file: str,
    unified_graph: dict,
    max_depth: int = 1
) -> list[str]:

    related_files = get_related_files(
        start_file,
        unified_graph["file_adjacency"],
        max_depth
    )

    all_files = [
        normalize_path(start_file)
    ] + related_files

    chunk_ids = []

    for file_path in all_files:
        chunk_ids.extend(
            unified_graph["file_to_chunks"].get(file_path, [])
        )

    return list(dict.fromkeys(chunk_ids))



def get_related_chunks_from_function(
    start_chunk_id: str,
    unified_graph: dict,
    function_depth: int = 1,
    file_depth: int = 1,
    direction: str = "forward",
) -> list[str]:
    """
    Traverse function-call and file-dependency graphs
    together using cross-layer BFS.
    """

    if function_depth < 0 or file_depth < 0:
        raise ValueError("Traversal depths cannot be negative")

    # 1. Build reverse mapping: chunk ID -> file path
    chunk_to_file = {}

    for file_path, chunk_ids in unified_graph["file_to_chunks"].items():
        for chunk_id in chunk_ids:
            chunk_to_file[chunk_id] = file_path

    if start_chunk_id not in chunk_to_file:
        return []

    if direction not in {"forward", "reverse", "both"}:
        raise ValueError("direction must be forward, reverse, or both")

    function_adjacency = unified_graph["function_adjacency"]
    reverse_function_adjacency = unified_graph.get(
        "reverse_function_adjacency",
        {},
    )
    file_adjacency = unified_graph["file_adjacency"]
    reverse_file_adjacency = unified_graph.get(
        "reverse_file_adjacency",
        {},
    )

    # 2. BFS state:
    # (chunk_id, function_depth_used, file_depth_used)
    from collections import deque

    queue = deque([
        (start_chunk_id, 0, 0)
    ])

    visited_states = set()
    visited_chunks = []

    while queue:

        chunk_id, current_function_depth, current_file_depth = (
            queue.popleft()
        )

        state = (
            chunk_id,
            current_function_depth,
            current_file_depth
        )

        if state in visited_states:
            continue

        visited_states.add(state)

        if chunk_id not in visited_chunks:
            visited_chunks.append(chunk_id)

        current_file = chunk_to_file[chunk_id]

        # 3. Traverse function-call relationships
        if current_function_depth < function_depth:

            function_neighbors = function_adjacency.get(chunk_id, [])
            if direction in {"reverse", "both"}:
                function_neighbors = [
                    *function_neighbors,
                    *reverse_function_adjacency.get(chunk_id, []),
                ]
            for neighbor in function_neighbors:

                if neighbor in chunk_to_file:

                    queue.append((
                        neighbor,
                        current_function_depth + 1,
                        current_file_depth
                    ))

        # 4. Traverse file dependency relationships
        if current_file_depth < file_depth:

            file_neighbors = file_adjacency.get(
                normalize_path(current_file), []
            )
            if direction in {"reverse", "both"}:
                file_neighbors = [
                    *file_neighbors,
                    *reverse_file_adjacency.get(
                        normalize_path(current_file),
                        [],
                    ),
                ]
            for neighbor_file in file_neighbors:

                neighbor_file = normalize_path(neighbor_file)

                # Retrieve all chunks from the dependent file
                neighbor_chunks = unified_graph[
                    "file_to_chunks"
                ].get(neighbor_file, [])

                for neighbor_chunk in neighbor_chunks:

                    queue.append((
                        neighbor_chunk,
                        current_function_depth,
                        current_file_depth + 1
                    ))

    return visited_chunks


def get_chunk_graph_distances(
    start_chunk_id: str,
    unified_graph: dict,
    function_depth: int = 1,
    file_depth: int = 1,
    direction: str = "forward",
) -> dict[str, int]:
    """
    Return the minimum graph distance from the starting
    chunk to every reachable chunk.

    Function-call transition cost: 1
    File-dependency transition cost: 1
    """

    if function_depth < 0 or file_depth < 0:
        raise ValueError("Traversal depths cannot be negative")

    # Build reverse mapping: chunk ID -> file path
    chunk_to_file = {}

    for file_path, chunk_ids in unified_graph["file_to_chunks"].items():
        for chunk_id in chunk_ids:
            chunk_to_file[chunk_id] = file_path

    if start_chunk_id not in chunk_to_file:
        return {}

    if direction not in {"forward", "reverse", "both"}:
        raise ValueError("direction must be forward, reverse, or both")

    function_adjacency = unified_graph["function_adjacency"]
    reverse_function_adjacency = unified_graph.get(
        "reverse_function_adjacency",
        {},
    )
    file_adjacency = unified_graph["file_adjacency"]
    reverse_file_adjacency = unified_graph.get(
        "reverse_file_adjacency",
        {},
    )

    # State tracks both depth budgets.
    queue = deque([(start_chunk_id, 0, 0, 0)])

    distances = {}
    visited_states = set()

    while queue:

        chunk_id, function_used, file_used, distance = queue.popleft()

        state = (chunk_id, function_used, file_used)

        if state in visited_states:
            continue

        visited_states.add(state)

        distances[chunk_id] = min(
            distance,
            distances.get(chunk_id, float("inf"))
        )

        current_file = chunk_to_file[chunk_id]

        # Function-call transition
        if function_used < function_depth:

            function_neighbors = function_adjacency.get(chunk_id, [])
            if direction in {"reverse", "both"}:
                function_neighbors = [
                    *function_neighbors,
                    *reverse_function_adjacency.get(chunk_id, []),
                ]
            for neighbor in function_neighbors:

                if neighbor in chunk_to_file:
                    queue.append((
                        neighbor,
                        function_used + 1,
                        file_used,
                        distance + 1
                    ))

        # File-dependency transition
        if file_used < file_depth:

            file_neighbors = file_adjacency.get(
                normalize_path(current_file), []
            )
            if direction in {"reverse", "both"}:
                file_neighbors = [
                    *file_neighbors,
                    *reverse_file_adjacency.get(
                        normalize_path(current_file),
                        [],
                    ),
                ]
            for neighbor_file in file_neighbors:

                neighbor_file = normalize_path(neighbor_file)

                for neighbor_chunk in unified_graph[
                    "file_to_chunks"
                ].get(neighbor_file, []):

                    queue.append((
                        neighbor_chunk,
                        function_used,
                        file_used + 1,
                        distance + 1
                    ))

    return distances
