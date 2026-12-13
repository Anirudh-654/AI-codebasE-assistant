
from pathlib import PurePosixPath


def normalize_path(file_path: str) -> str:
    return PurePosixPath(
        file_path.replace("\\", "/")
    ).as_posix().lstrip("./")


def build_function_lookup(
    chunks: list[dict]
) -> dict[str, list[dict]]:

    function_lookup = {}

    for chunk in chunks:
        if chunk["type"] not in {"function", "method"}:
            continue

        function_lookup.setdefault(
            chunk["name"], []
        ).append(chunk)

    return function_lookup


def resolve_function_call(
    call: dict,
    function_lookup: dict[str, list[dict]]
) -> dict | None:

    called_name = call["called_name"]
    candidates = function_lookup.get(called_name, [])

    if not candidates:
        return None

    caller_file = normalize_path(call["file_path"])

    local_matches = [
        chunk for chunk in candidates
        if normalize_path(chunk["file_path"]) == caller_file
    ]

    if len(local_matches) == 1:
        return local_matches[0]

    if len(local_matches) > 1:
        return None

    if len(candidates) == 1:
        return candidates[0]

    return None


def resolve_imported_function_call(
    call: dict,
    imports: list[dict],
    chunks: list[dict]
) -> dict | None:

    caller_file = normalize_path(call["file_path"])
    called_name = call["called_name"]

    for imported in imports:

        if normalize_path(imported["file_path"]) != caller_file:
            continue

        symbol = imported.get("symbol")
        local_name = imported.get("alias") or symbol

        if local_name != called_name or not symbol:
            continue

        module = imported.get("module")

        if not module:
            continue

        module_path = module.replace(".", "/")

        possible_paths = {
            module_path + ".py",
            module_path + "/__init__.py"
        }

        candidates = []

        for chunk in chunks:

            if chunk["type"] not in {"function", "method"}:
                continue

            if chunk["name"] != symbol:
                continue

            chunk_path = normalize_path(chunk["file_path"])

            if any(
                chunk_path == path
                or chunk_path.endswith("/" + path)
                for path in possible_paths
            ):
                candidates.append(chunk)

        if len(candidates) == 1:
            return candidates[0]

    return None


def resolve_all_function_calls(
    calls: list[dict],
    chunks: list[dict],
    imports: list[dict] | None = None
) -> list[dict]:

    function_lookup = build_function_lookup(chunks)
    imports = imports or []

    resolved_calls = []

    for call in calls:

        # First try normal function resolution
        target = resolve_function_call(
            call,
            function_lookup
        )

        # If ambiguous or unavailable, try imported symbols
        if target is None:
            target = resolve_imported_function_call(
                call,
                imports,
                chunks
            )

        if target is None:
            continue

        resolved_calls.append({
            **call,
            "target_chunk_id": target["chunk_id"],
            "target_file": target["file_path"],
            "target_name": target["name"],
            "target_type": target["type"]
        })

    return resolved_calls
