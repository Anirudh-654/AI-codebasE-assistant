
from app.ingestion.repository_pipeline import process_repository
from app.ingestion.call_extractor import extract_document_calls

from app.graph.function_resolver import resolve_all_function_calls
from app.graph.function_call_graph import build_function_call_graph

from app.vector_store.hybrid_search import hybrid_search


# =========================================================
# 1. PROCESS REPOSITORY
# =========================================================

print("\n========== REPOSITORY PROCESSING ==========")

repository = process_repository("repositories/flask")

documents = repository["documents"]
chunks = repository["chunks"]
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

print("Function calls:", len(calls))
print("Resolved calls:", len(resolved_calls))
print("Function edges:", function_call_graph["total_edges"])


# =========================================================
# 3. DEFINE TEST QUERY
# =========================================================

query = (
    "Explain Flask's HTTP request lifecycle, including "
    "the WSGI application entry point wsgi_app, "
    "dispatch_request, and full_dispatch_request."
)

print("\n========== QUERY ==========")
print(query)


# =========================================================
# 4. HYBRID SEARCH WITHOUT GRAPHRAG
# =========================================================

print("\n========== HYBRID SEARCH ==========")

baseline_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=8,
    rerank=True,
    include_graph_context=False
)

print("\nBaseline results:")

for rank, result in enumerate(baseline_results, start=1):
    print(
        rank,
        result["chunk_id"],
        result.get("name"),
        result.get("file_path")
    )


# =========================================================
# 5. HYBRID SEARCH WITH UNIFIED GRAPHRAG
# =========================================================

print("\n========== HYBRID + GRAPHRAG ==========")

graphrag_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=8,
    rerank=False,
    include_graph_context=True,
    dependency_graph=dependency_graph,
    function_call_graph=function_call_graph,
    graph_depth=2,
    graph_limit=20
)

print("\nGraphRAG results:")

for rank, result in enumerate(graphrag_results, start=1):
    print(
        rank,
        result["chunk_id"],
        result.get("name"),
        result.get("file_path"),
        "Graph distance:",
        result.get("graph_distance")
    )


# =========================================================
# 6. COMPARE RESULTS
# =========================================================

print("\n========== RESULT COMPARISON ==========")

baseline_ids = {
    result["chunk_id"]
    for result in baseline_results
}

graphrag_ids = {
    result["chunk_id"]
    for result in graphrag_results
}

print("Baseline result count:", len(baseline_results))
print("GraphRAG result count:", len(graphrag_results))

print(
    "Common chunks:",
    len(baseline_ids.intersection(graphrag_ids))
)

print(
    "New GraphRAG chunks:",
    len(graphrag_ids - baseline_ids)
)

print(
    "Chunks removed from baseline:",
    len(baseline_ids - graphrag_ids)
)


# =========================================================
# 7. CHECK EXPECTED FUNCTIONS
# =========================================================

expected_functions = {
    "wsgi_app",
    "dispatch_request",
    "full_dispatch_request"
}

baseline_names = {
    result.get("name")
    for result in baseline_results
}

graphrag_names = {
    result.get("name")
    for result in graphrag_results
}

print("\nExpected functions:", expected_functions)

print(
    "Baseline coverage:",
    expected_functions.intersection(baseline_names)
)

print(
    "GraphRAG coverage:",
    expected_functions.intersection(graphrag_names)
)

print("\nGraphRAG integration test completed.")
