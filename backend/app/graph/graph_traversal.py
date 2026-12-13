
from collections import deque


def build_adjacency_list(dependency_graph: dict) -> dict:
    """
    Convert dependency edges into an adjacency list.
    """

    adjacency_list = {}

    for edge in dependency_graph["edges"]:
        source = edge["source_file"]
        target = edge["target_file"]

        if source not in adjacency_list:
            adjacency_list[source] = []

        adjacency_list[source].append(target)

    return adjacency_list


def build_reverse_adjacency_list(dependency_graph: dict) -> dict:
    """
    Map each imported file to the files that import it.
    """

    reverse_adjacency_list = {}

    for edge in dependency_graph["edges"]:
        source = edge["source_file"]
        target = edge["target_file"]

        if target not in reverse_adjacency_list:
            reverse_adjacency_list[target] = []

        reverse_adjacency_list[target].append(source)

    return reverse_adjacency_list


def get_related_files(
    start_file: str,
    adjacency_list: dict,
    max_depth: int = 2
) -> list[str]:
    """
    Discover related files using BFS.
    """

    visited = {start_file}
    queue = deque([(start_file, 0)])

    related_files = []

    while queue:
        current_file, depth = queue.popleft()

        if depth >= max_depth:
            continue

        for neighbor in adjacency_list.get(current_file, []):

            if neighbor not in visited:
                visited.add(neighbor)
                related_files.append(neighbor)

                queue.append((neighbor, depth + 1))

    return related_files


def build_bidirectional_graph(dependency_graph: dict) -> dict:
    """
    Build a graph containing both forward and reverse dependencies.
    """

    graph = {}

    for edge in dependency_graph["edges"]:
        source = edge["source_file"]
        target = edge["target_file"]

        graph.setdefault(source, set()).add(target)
        graph.setdefault(target, set()).add(source)

    return {
        file: list(neighbors)
        for file, neighbors in graph.items()
    }
