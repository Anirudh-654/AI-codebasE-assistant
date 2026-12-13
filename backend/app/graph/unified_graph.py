
def normalize_path(file_path: str) -> str:
    return file_path.replace("\\", "/").lstrip("./")


def build_unified_graph(
    dependency_graph: dict,
    function_call_graph: dict,
    chunks: list[dict]
) -> dict:
    """
    Combine file dependencies, function calls,
    and file-to-chunk mappings.
    """

    unified_graph = {
        "file_edges": [],
        "function_edges": [],
        "file_adjacency": {},
        "function_adjacency": {},
        "reverse_file_adjacency": {},
        "reverse_function_adjacency": {},
        "file_to_chunks": {}
    }

    # 1. Build file-to-chunk mapping
    for chunk in chunks:
        file_path = normalize_path(chunk["file_path"])

        unified_graph["file_to_chunks"].setdefault(
            file_path, []
        ).append(chunk["chunk_id"])

    # 2. Add file-level dependencies
    for edge in dependency_graph.get("edges", []):

        source = normalize_path(edge["source_file"])
        target = normalize_path(edge["target_file"])

        unified_graph["file_edges"].append(edge)

        unified_graph["file_adjacency"].setdefault(
            source, []
        ).append(target)
        unified_graph["reverse_file_adjacency"].setdefault(
            target, []
        ).append(source)

    # 3. Add function-level dependencies
    for edge in function_call_graph.get("edges", []):

        source = edge["source_chunk_id"]
        target = edge["target_chunk_id"]

        unified_graph["function_edges"].append(edge)

        unified_graph["function_adjacency"].setdefault(
            source, []
        ).append(target)
        unified_graph["reverse_function_adjacency"].setdefault(
            target, []
        ).append(source)

    # 4. Statistics
    unified_graph["total_file_edges"] = len(
        unified_graph["file_edges"]
    )

    unified_graph["total_function_edges"] = len(
        unified_graph["function_edges"]
    )

    unified_graph["total_files"] = len(
        unified_graph["file_to_chunks"]
    )

    return unified_graph
