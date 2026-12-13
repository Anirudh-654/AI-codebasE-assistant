
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search
from app.graph.graph_traversal import build_bidirectional_graph
from app.graph.graph_retrieval import graph_retrieve

from app.embeddings.reranker import rerank_results

repository = process_repository("repositories/flask")

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

query = "How does Flask handle HTTP requests?"

expected_ids = [
    "chunk_521",
    "chunk_506",
    "chunk_507"
]

original_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

graph = build_bidirectional_graph(dependency_graph)

raw_candidates = graph_retrieve(
    retrieved_chunks=original_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=2
)

original_ids = {
    result["chunk_id"]
    for result in original_results
}

graph_candidates = [
    chunk
    for chunk in raw_candidates
    if chunk["chunk_id"] not in original_ids
]

print("\nTotal graph candidates:", len(graph_candidates))

# Test Cross-Encoder on the complete graph candidate set.
reranked = rerank_results(
    query=query,
    results=graph_candidates,
    limit=len(graph_candidates)
)

print("\n========== CROSS-ENCODER GROUND TRUTH RANKING ==========")

rank_lookup = {
    result["chunk_id"]: rank
    for rank, result in enumerate(reranked, start=1)
}

for chunk_id in expected_ids:

    print(
        chunk_id,
        "Rank:",
        rank_lookup.get(chunk_id, "NOT FOUND")
    )

print("\n========== TOP 15 CROSS-ENCODER RESULTS ==========")

for rank, result in enumerate(reranked[:15], start=1):

    print(
        rank,
        result["chunk_id"],
        result["name"],
        result["file_path"]
    )
