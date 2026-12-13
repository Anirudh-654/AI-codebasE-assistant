
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import (
    hybrid_search,
    rank_graph_chunks_by_relevance
)
from app.graph.graph_traversal import build_bidirectional_graph
from app.graph.graph_retrieval import graph_retrieve
from app.embeddings.reranker import rerank_results

repository = process_repository("repositories/flask")

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

query = (
    "Explain Flask's HTTP request lifecycle, including "
    "the WSGI application entry point wsgi_app, "
    "dispatch_request, and full_dispatch_request."
)

# 1. Original hybrid results
original_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

print("\n========== ORIGINAL RESULTS ==========")

for result in original_results:
    print(result["chunk_id"], result["name"])

# 2. Graph retrieval
graph = build_bidirectional_graph(dependency_graph)

graph_candidates = graph_retrieve(
    retrieved_chunks=original_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=2
)

# 3. Rank graph candidates
ranked_graph = rank_graph_chunks_by_relevance(
    query=query,
    graph_results=graph_candidates,
    original_results=original_results,
    limit=20,
    similarity_threshold=0.0
)

# 4. Combine original and graph candidates
combined = []
seen = set()

for result in original_results + ranked_graph:
    chunk_id = result["chunk_id"]

    if chunk_id not in seen:
        combined.append(result.copy())
        seen.add(chunk_id)

print("\nCombined candidates:", len(combined))

# 5. Perform the final Cross-Encoder ranking
final_results = rerank_results(
    query=query,
    results=combined,
    limit=len(combined)
)

print("\n========== FINAL CROSS-ENCODER RANKING ==========")

expected = {
    "chunk_521",
    "chunk_506",
    "chunk_507"
}

rank_lookup = {}

for rank, result in enumerate(final_results, start=1):
    chunk_id = result["chunk_id"]
    rank_lookup[chunk_id] = rank

    if chunk_id in expected or rank <= 10:
        print(
            rank,
            chunk_id,
            result["name"],
            round(result["reranker_score"], 4)
        )

print("\n========== EXPECTED CHUNK RANKS ==========")

for chunk_id in expected:
    print(
        chunk_id,
        "Rank:",
        rank_lookup.get(chunk_id, "NOT FOUND")
    )

