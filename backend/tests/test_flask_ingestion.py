
from app.ingestion.repository_pipeline import process_repository
from app.ingestion.call_extractor import extract_document_calls

from app.graph.function_resolver import resolve_all_function_calls
from app.graph.function_call_graph import (
    build_function_call_graph,
    find_caller_chunk
)
from app.graph.unified_graph import build_unified_graph


# =========================================================
# 1. PROCESS FLASK REPOSITORY
# =========================================================

repository = process_repository("repositories/flask")

documents = repository["documents"]
chunks = repository["chunks"]
imports = repository["imports"]
dependency_graph = repository["dependency_graph"]


# =========================================================
# 2. EXTRACT FUNCTION CALLS
# =========================================================

print("\n========== FUNCTION CALL EXTRACTION ==========")

calls = extract_document_calls(documents)

print("Total calls extracted:", len(calls))


# =========================================================
# 3. RESOLVE FUNCTION CALLS
# =========================================================

print("\n========== FUNCTION CALL RESOLUTION ==========")

resolved_calls = resolve_all_function_calls(
    calls=calls,
    chunks=chunks,
    imports=imports
)

print("Total calls:", len(calls))
print("Resolved calls:", len(resolved_calls))
print("Unresolved calls:", len(calls) - len(resolved_calls))


# =========================================================
# 4. DIAGNOSE MISSING CALLER CHUNKS
# =========================================================

print("\n========== RESOLUTION DIAGNOSTICS ==========")

missing_caller = []
missing_target = []

for call in resolved_calls:

    caller_chunk = find_caller_chunk(
        call,
        chunks
    )

    if caller_chunk is None:
        missing_caller.append(call)

    if not call.get("target_chunk_id"):
        missing_target.append(call)

print("Resolved calls:", len(resolved_calls))
print("Missing caller chunks:", len(missing_caller))
print("Missing target IDs:", len(missing_target))

print(
    "Calls with matching caller chunks:",
    len(resolved_calls) - len(missing_caller)
)

print("\nFirst 15 calls without caller chunks:")

for call in missing_caller[:15]:

    print(
        "File:", call.get("file_path"),
        "| Caller:", call.get("caller"),
        "| Called:", call.get("called_name"),
        "| Line:", call.get("line")
    )


# =========================================================
# 5. BUILD FUNCTION CALL GRAPH
# =========================================================

print("\n========== FUNCTION CALL GRAPH ==========")

function_call_graph = build_function_call_graph(
    resolved_calls=resolved_calls,
    chunks=chunks
)

print(
    "Total function edges:",
    function_call_graph["total_edges"]
)

print(
    "Functions with outgoing calls:",
    len(function_call_graph["adjacency_list"])
)

expected_edges = (
    len(resolved_calls)
    - len(missing_caller)
)

print("Expected edges:", expected_edges)
print("Actual edges:", function_call_graph["total_edges"])
print(
    "Discarded after caller matching:",
    expected_edges - function_call_graph["total_edges"]
)


# =========================================================
# 6. INSPECT SAMPLE FUNCTION EDGES
# =========================================================

print("\n========== SAMPLE FUNCTION CALL EDGES ==========")

for edge in function_call_graph["edges"][:15]:

    print(
        edge["source_chunk_id"],
        edge["source_name"],
        "->",
        edge["target_chunk_id"],
        edge["target_name"],
        "|",
        edge["source_file"],
        "->",
        edge["target_file"]
    )


# =========================================================
# 7. BUILD UNIFIED GRAPH
# =========================================================

print("\n========== UNIFIED GRAPH ==========")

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
# 8. FINAL SUMMARY
# =========================================================

print("\n========== FINAL SUMMARY ==========")

print("Documents:", len(documents))
print("Chunks:", len(chunks))
print("Extracted calls:", len(calls))
print("Resolved calls:", len(resolved_calls))
print("Unresolved calls:", len(calls) - len(resolved_calls))
print("Missing caller chunks:", len(missing_caller))
print("Function graph edges:", function_call_graph["total_edges"])
print("Unified file edges:", unified_graph["total_file_edges"])
print("Unified function edges:", unified_graph["total_function_edges"])
