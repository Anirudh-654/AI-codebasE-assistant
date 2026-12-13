
def find_caller_chunk(
    call: dict,
    chunks: list[dict]
) -> dict | None:
    """
    Find the chunk containing the function that made the call.
    """

    caller_name = call.get("caller")

    if not caller_name:
        return None

    # For methods such as UserService.login,
    # the actual method chunk name is login.
    simple_caller_name = caller_name.split(".")[-1]

    caller_file = call["file_path"].replace("\\", "/")

    candidates = [
        chunk
        for chunk in chunks
        if (
            chunk["name"] == simple_caller_name
            and chunk["type"] in {"function", "method"}
            and chunk["file_path"].replace("\\", "/") == caller_file
        )
    ]

    # Avoid creating incorrect relationships
    # when multiple definitions match.
    if len(candidates) == 1:
        return candidates[0]

    return None


def build_function_call_graph(
    resolved_calls: list[dict],
    chunks: list[dict]
) -> dict:
    """
    Build a directed graph representing function calls.

    Each edge represents:
    caller function -> called function
    """

    edges = []
    adjacency_list = {}

    for call in resolved_calls:

        source_chunk = find_caller_chunk(
            call,
            chunks
        )

        if source_chunk is None:
            continue

        target_chunk_id = call.get("target_chunk_id")

        if not target_chunk_id:
            continue

        edge = {
            "source_chunk_id": source_chunk["chunk_id"],
            "source_file": source_chunk["file_path"],
            "source_name": source_chunk["name"],
            "target_chunk_id": target_chunk_id,
            "target_file": call["target_file"],
            "target_name": call["target_name"],
            "called_name": call["called_name"],
            "line": call["line"]
        }

        edges.append(edge)

        adjacency_list.setdefault(
            source_chunk["chunk_id"], []
        ).append(target_chunk_id)

    return {
        "edges": edges,
        "adjacency_list": adjacency_list,
        "total_edges": len(edges)
    }
