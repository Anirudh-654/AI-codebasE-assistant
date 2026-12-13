
from app.ingestion.repository_pipeline import process_repository

from app.graph.graph_traversal import (
    build_bidirectional_graph
)

from app.graph.graph_retrieval import (
    graph_retrieve,
    rank_graph_chunks_by_relevance
)


# ============================================================
# STEP 1: PROCESS REPOSITORY
# ============================================================

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]
dependency_graph = repository_data["dependency_graph"]


# ============================================================
# STEP 2: BUILD BIDIRECTIONAL GRAPH
# ============================================================

graph = build_bidirectional_graph(dependency_graph)


# ============================================================
# STEP 3: SELECT INITIAL RETRIEVED CHUNK
# ============================================================

initial_chunk = next(
    chunk for chunk in chunks
    if chunk["name"] == "app.py"
)

initial_results = [initial_chunk]


print("\n========== ORIGINAL RESULTS ==========")

for chunk in initial_results:
    print(
        chunk["name"],
        "|",
        chunk["file_path"]
    )


# ============================================================
# STEP 4: GRAPH RETRIEVAL
# ============================================================

graph_results = graph_retrieve(
    retrieved_chunks=initial_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=1
)


print("\n========== ALL GRAPH RESULTS ==========")

for chunk in graph_results:
    print(
        chunk["name"],
        "|",
        chunk["file_path"]
    )


# ============================================================
# STEP 5: RELEVANCE RANKING
# ============================================================

query = "Where is the addition of two numbers implemented?"

threshold = 0.40

ranked_results = rank_graph_chunks_by_relevance(
    query=query,
    graph_results=graph_results,
    original_results=initial_results,
    limit=5,
    similarity_threshold=threshold
)


# ============================================================
# STEP 6: DISPLAY RANKED RESULTS
# ============================================================

print("\n========== GRAPH RELEVANCE RANKING ==========")

for chunk in ranked_results:

    print(
        chunk["name"],
        "|",
        chunk["file_path"],
        "| Score:",
        round(chunk["graph_relevance_score"], 4)
    )


# ============================================================
# STEP 7: DISPLAY SUMMARY
# ============================================================

print("\n========== SUMMARY ==========")

print("Original chunks:", len(initial_results))

print("Graph-expanded chunks:", len(graph_results))

print(
    "Additional graph chunks:",
    len(graph_results) - len(initial_results)
)

print("Similarity threshold:", threshold)

print("Relevant additional chunks:", len(ranked_results))
