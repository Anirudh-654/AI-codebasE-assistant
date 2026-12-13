
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search
from app.graph.graph_traversal import build_bidirectional_graph
from app.graph.graph_retrieval import (
    graph_retrieve,
    rank_graph_chunks_by_relevance
)

# ============================================================
# 1. PROCESS REPOSITORY
# ============================================================

repository = process_repository("repositories/flask")

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

query = "How does Flask handle HTTP requests?"

expected_ids = [
    "chunk_521",
    "chunk_506",
    "chunk_507"
]

# ============================================================
# 2. ORIGINAL HYBRID RETRIEVAL
# ============================================================

original_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

# ============================================================
# 3. GRAPH RETRIEVAL
# ============================================================

graph = build_bidirectional_graph(dependency_graph)

raw_candidates = graph_retrieve(
    retrieved_chunks=original_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=2
)

print("\nTotal raw graph candidates:", len(raw_candidates))

# ============================================================
# 4. CROSS-ENCODER RANKING
# ============================================================

ranked = rank_graph_chunks_by_relevance(
    query=query,
    graph_results=raw_candidates,
    original_results=original_results,
    limit=len(raw_candidates),
    similarity_threshold=0.0
)

print("Total ranked graph candidates:", len(ranked))

# ============================================================
# 5. GROUND TRUTH ANALYSIS
# ============================================================

print("\n========== GROUND TRUTH CROSS-ENCODER ANALYSIS ==========")

chunk_lookup = {
    chunk["chunk_id"]: chunk
    for chunk in chunks
}

rank_lookup = {
    result["chunk_id"]: (rank, result)
    for rank, result in enumerate(ranked, start=1)
}

for chunk_id in expected_ids:

    chunk = chunk_lookup.get(chunk_id)

    print("\nExpected chunk:", chunk_id)

    if chunk is None:
        print("Chunk not found in repository!")
        continue

    print("Name:", chunk["name"])
    print("File:", chunk["file_path"])

    if chunk_id in rank_lookup:

        rank, result = rank_lookup[chunk_id]

        print(
            "Cross-Encoder score:",
            round(result["reranker_score"], 4)
        )

        print("Cross-Encoder ranking:", rank)

    else:
        print("NOT DISCOVERED OR NOT RANKED")

# ============================================================
# 6. TOP 15 GRAPH CANDIDATES
# ============================================================

print("\n========== TOP 15 CROSS-ENCODER GRAPH CANDIDATES ==========")

for rank, result in enumerate(ranked[:15], start=1):

    print(
        f"Rank {rank}:",
        result["chunk_id"],
        "|",
        result["name"],
        "| Score:",
        round(result["reranker_score"], 4),
        "|",
        result["file_path"]
    )

# ============================================================
# 7. SUMMARY
# ============================================================

found = sum(
    1 for chunk_id in expected_ids
    if chunk_id in rank_lookup
)

print("\n========== SUMMARY ==========")

print("Expected chunks:", len(expected_ids))
print("Discovered and ranked:", found)
print("Missing:", len(expected_ids) - found)
