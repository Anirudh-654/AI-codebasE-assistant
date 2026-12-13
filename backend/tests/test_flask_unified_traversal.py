
from app.ingestion.repository_pipeline import process_repository
from app.ingestion.call_extractor import extract_document_calls

from app.graph.function_resolver import resolve_all_function_calls
from app.graph.function_call_graph import build_function_call_graph

from app.graph.unified_graph import build_unified_graph

from app.graph.unified_traversal import (
    get_related_chunks_from_function,
    get_chunk_graph_distances
)


# =========================================================
# 1. PROCESS FLASK REPOSITORY
# =========================================================

print("\n========== REPOSITORY PROCESSING ==========")

repository = process_repository("repositories/flask")

documents = repository["documents"]
chunks = repository["chunks"]
chunk_lookup = {
    chunk["chunk_id"]: chunk
    for chunk in chunks
}
imports = repository["imports"]
dependency_graph = repository["dependency_graph"]


# =========================================================
# 2. BUILD FUNCTION CALL GRAPH
# =========================================================

print("\n========== FUNCTION CALL GRAPH ==========")

calls = extract_document_calls(documents)

resolved_calls = resolve_all_function_calls(
    calls=calls,
    chunks=chunks,
    imports=imports
)

function_call_graph = build_function_call_graph(
    resolved_calls=resolved_calls,
    chunks=chunks
)

print("Extracted calls:", len(calls))
print("Resolved calls:", len(resolved_calls))
print(
    "Function graph edges:",
    function_call_graph["total_edges"]
)


# =========================================================
# 3. BUILD UNIFIED GRAPH
# =========================================================

print("\n========== BUILDING UNIFIED GRAPH ==========")

unified_graph = build_unified_graph(
    dependency_graph=dependency_graph,
    function_call_graph=function_call_graph,
    chunks=chunks
)

print(
    "File dependency edges:",
    unified_graph["total_file_edges"]
)

print(
    "Function call edges:",
    unified_graph["total_function_edges"]
)

print(
    "Files mapped:",
    unified_graph["total_files"]
)



# =========================================================
# 4. SELECT A MEANINGFUL STARTING FUNCTION
# =========================================================

print("\n========== SELECTING STARTING FUNCTION ==========")

start_chunk = next(
    (
        chunk for chunk in chunks
        if chunk["name"] == "wsgi_app"
        and chunk["file_path"].replace("\\", "/").endswith(
            "src/flask/app.py"
        )
    ),
    None
)

if start_chunk is None:
    raise RuntimeError("Flask wsgi_app function not found.")

start_chunk_id = start_chunk["chunk_id"]

print("Starting chunk:", start_chunk_id)
print("Starting function:", start_chunk["name"])
print("Starting file:", start_chunk["file_path"])



# =========================================================
# 5. PERFORM UNIFIED GRAPH TRAVERSAL
# =========================================================

print("\n========== UNIFIED GRAPH TRAVERSAL ==========")

related_chunk_ids = get_related_chunks_from_function(
    start_chunk_id=start_chunk_id,
    unified_graph=unified_graph,
    function_depth=2,
    file_depth=1
)

print("Related chunks retrieved:", len(related_chunk_ids))


# =========================================================
# 6. CALCULATE GRAPH DISTANCES
# =========================================================

print("\n========== GRAPH DISTANCES ==========")

distances = get_chunk_graph_distances(
    start_chunk_id=start_chunk_id,
    unified_graph=unified_graph,
    function_depth=2,
    file_depth=1
)

for chunk_id, distance in sorted(
    distances.items(),
    key=lambda item: (item[1], item[0])
):
    chunk = chunk_lookup.get(chunk_id)

    if chunk:
        print(
            f"Distance: {distance} | "
            f"Chunk: {chunk_id} | "
            f"Name: {chunk['name']} | "
            f"Type: {chunk['type']} | "
            f"File: {chunk['file_path']}"
        )


# =========================================================
# 7. DISPLAY RETRIEVED CODE
# =========================================================

print("\n========== RETRIEVED RELATED CHUNKS ==========")

for chunk_id in related_chunk_ids:

    chunk = chunk_lookup.get(chunk_id)

    if chunk is None:
        continue

    print("\n----------------------------------------")
    print("Chunk ID:", chunk_id)
    print("Name:", chunk["name"])
    print("Type:", chunk["type"])
    print("File:", chunk["file_path"])
    print(
        "Lines:",
        chunk["start_line"],
        "-",
        chunk["end_line"]
    )
    print("----------------------------------------")
    print(chunk["code"][:500])


# =========================================================
# 8. FINAL SUMMARY
# =========================================================

print("\n========== FINAL SUMMARY ==========")

print("Total repository chunks:", len(chunks))
print("Starting function:", start_chunk["name"])
print("Retrieved related chunks:", len(related_chunk_ids))
print("Chunks with calculated distances:", len(distances))

print("\nUnified graph traversal test completed.")
