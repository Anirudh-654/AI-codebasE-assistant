from app.ingestion.repository_pipeline import process_repository
from app.ingestion.call_extractor import extract_document_calls
from app.graph.function_resolver import resolve_all_function_calls
from app.graph.function_call_graph import build_function_call_graph
from app.graph.unified_graph import build_unified_graph


# Step 1: Process Flask repository
result = process_repository("repositories/flask")

documents = result["documents"]
chunks = result["chunks"]
imports = result["imports"]
dependency_graph = result["dependency_graph"]


# Step 2: Extract function calls
calls = extract_document_calls(documents)


# Step 3: Resolve function calls
resolved_calls = resolve_all_function_calls(
    calls=calls,
    chunks=chunks,
    imports=imports
)


# Step 4: Build function-call graph
function_graph = build_function_call_graph(
    resolved_calls=resolved_calls,
    chunks=chunks
)


# Step 5: Build unified graph
unified_graph = build_unified_graph(
    dependency_graph=dependency_graph,
    function_call_graph=function_graph,
    chunks=chunks
)


# Step 6: Display results
print("\n========== UNIFIED GRAPH SUMMARY ==========")

print("Total files:", unified_graph["total_files"])
print("Total file edges:", unified_graph["total_file_edges"])
print("Total function edges:", unified_graph["total_function_edges"])

print("\nFile adjacency sample:")
for source, targets in list(unified_graph["file_adjacency"].items())[:5]:
    print(source, "->", targets)

print("\nFunction adjacency sample:")
for source, targets in list(unified_graph["function_adjacency"].items())[:5]:
    print(source, "->", targets)