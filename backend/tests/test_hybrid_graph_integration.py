
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search


# ============================================================
# STEP 1: PROCESS REPOSITORY
# ============================================================

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]
dependency_graph = repository_data["dependency_graph"]

query = "Where is the addition of two numbers implemented?"


# ============================================================
# STEP 2: NORMAL HYBRID SEARCH
# ============================================================

normal_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=3
)


# ============================================================
# STEP 3: GRAPH-ENABLED HYBRID SEARCH
# ============================================================

graph_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=3,
    include_graph_context=True,
    dependency_graph=dependency_graph,
    graph_depth=1,
    graph_similarity_threshold=0.40,
    graph_limit=5
)


# ============================================================
# STEP 4: GRAPH + PARENT CONTEXT
# ============================================================

combined_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=3,
    include_graph_context=True,
    dependency_graph=dependency_graph,
    graph_depth=1,
    graph_similarity_threshold=0.40,
    graph_limit=5,
    include_parent_context=True
)


# ============================================================
# STEP 5: DISPLAY RESULTS
# ============================================================

def display_results(title, results):

    print(f"\n========== {title} ==========")

    for rank, result in enumerate(results, start=1):

        print(f"\nRank: {rank}")
        print("Name:", result["name"])
        print("Type:", result["type"])
        print("File:", result["file_path"])
        print("Chunk ID:", result["chunk_id"])

        print(
            "RRF score:",
            round(result["rrf_score"], 6)
            if "rrf_score" in result
            else "N/A"
        )

        print(
            "Graph relevance score:",
            round(result["graph_relevance_score"], 4)
            if "graph_relevance_score" in result
            else "N/A"
        )

        print(
            "Semantic similarity:",
            round(result["semantic_similarity"], 4)
            if "semantic_similarity" in result
            else "N/A"
        )

        print(
            "Normalized RRF:",
            round(result["normalized_rrf_score"], 4)
            if "normalized_rrf_score" in result
            else "N/A"
        )

        print(
            "Combined graph score:",
            round(result["combined_graph_score"], 4)
            if "combined_graph_score" in result
            else "N/A"
        )

    print("\nTotal chunks:", len(results))


display_results(
    "NORMAL HYBRID SEARCH",
    normal_results
)

display_results(
    "RELEVANCE-AWARE GRAPH RETRIEVAL",
    graph_results
)

display_results(
    "GRAPH + PARENT CONTEXT",
    combined_results
)


# ============================================================
# STEP 6: SUMMARY
# ============================================================

normal_ids = {
    result["chunk_id"]
    for result in normal_results
}

graph_ids = {
    result["chunk_id"]
    for result in graph_results
}

additional_ids = graph_ids - normal_ids


print("\n========== COMPARISON ==========")

print("Normal results:", len(normal_results))
print("Graph results:", len(graph_results))
print("Graph + parent results:", len(combined_results))

print("Additional graph chunks:", len(additional_ids))

print("\nAdditional chunk IDs:")

for chunk_id in additional_ids:
    print(chunk_id)
