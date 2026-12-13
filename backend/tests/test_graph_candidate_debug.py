
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search
from app.graph.graph_traversal import build_bidirectional_graph
from app.graph.graph_retrieval import (
    graph_retrieve,
    rank_graph_chunks_by_relevance
)

repository = process_repository("repositories/flask")

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

query = (
    "Explain Flask's HTTP request lifecycle, including "
    "the WSGI application entry point wsgi_app, "
    "dispatch_request, and full_dispatch_request."
)

# Step 1: Get original hybrid results without GraphRAG.
original_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

# Step 2: Discover graph candidates.
graph = build_bidirectional_graph(dependency_graph)

graph_candidates = graph_retrieve(
    retrieved_chunks=original_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=2
)

# Step 3: Rank graph candidates.
ranked_graph = rank_graph_chunks_by_relevance(
    query=query,
    graph_results=graph_candidates,
    original_results=original_results,
    limit=20,
    similarity_threshold=0.0
)

# Step 4: Inspect expected chunks.
expected_ids = ["chunk_521", "chunk_506", "chunk_507"]

print("\n========== GRAPH CANDIDATE DIAGNOSTICS ==========")

print("Original results:", len(original_results))
print("Raw graph candidates:", len(graph_candidates))
print("Ranked graph candidates:", len(ranked_graph))

rank_lookup = {
    result["chunk_id"]: (rank, result)
    for rank, result in enumerate(ranked_graph, start=1)
}

for chunk_id in expected_ids:
    print("\nExpected:", chunk_id)

    if chunk_id in rank_lookup:
        rank, result = rank_lookup[chunk_id]
        print("Graph candidate rank:", rank)
        print("Name:", result["name"])
        print("Reranker score:", result.get("reranker_score"))
    else:
        print("NOT PRESENT IN TOP 20 GRAPH CANDIDATES")

print("\n========== TOP 20 GRAPH CANDIDATES ==========")

for rank, result in enumerate(ranked_graph, start=1):
    print(
        rank,
        result["chunk_id"],
        result["name"],
        result.get("reranker_score")
    )
