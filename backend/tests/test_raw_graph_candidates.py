
def main() -> None:
    from app.ingestion.repository_pipeline import process_repository
    from app.vector_store.hybrid_search import hybrid_search
    from app.graph.graph_traversal import build_bidirectional_graph
    from app.graph.graph_retrieval import (
        graph_retrieve,
        rank_graph_chunks_by_relevance,
    )

    repository = process_repository("repositories/flask")
    chunks = repository["chunks"]
    dependency_graph = repository["dependency_graph"]
    query = "How does Flask handle HTTP requests?"

    original_results = hybrid_search(
        query=query,
        chunks=chunks,
        limit=5,
    )
    graph = build_bidirectional_graph(dependency_graph)
    raw_candidates = graph_retrieve(
        retrieved_chunks=original_results,
        all_chunks=chunks,
        graph=graph,
        max_depth=2,
    )

    print("\n========== RAW GRAPH RETRIEVAL ==========")
    print("Original chunks:", len(original_results))
    print("Raw graph candidates:", len(raw_candidates))

    original_ids = {
        chunk["chunk_id"]
        for chunk in original_results
    }
    new_candidates = [
        chunk
        for chunk in raw_candidates
        if chunk["chunk_id"] not in original_ids
    ]
    print("New raw candidates:", len(new_candidates))

    print("\n========== RELEVANCE THRESHOLD ANALYSIS ==========")
    for threshold in [0.0, 0.2, 0.3, 0.4, 0.5, 0.6]:
        ranked = rank_graph_chunks_by_relevance(
            query=query,
            graph_results=raw_candidates,
            original_results=original_results,
            limit=20,
            similarity_threshold=threshold,
        )
        print(
            f"Threshold {threshold:.1f}: "
            f"{len(ranked)} candidates"
        )

    print("\n========== TOP GRAPH CANDIDATES ==========")
    ranked = rank_graph_chunks_by_relevance(
        query=query,
        graph_results=raw_candidates,
        original_results=original_results,
        limit=15,
        similarity_threshold=0.0,
    )
    for chunk in ranked:
        print(
            chunk["chunk_id"],
            "|",
            chunk["name"],
            "|",
            chunk["file_path"],
            "| Similarity:",
            round(chunk["graph_similarity"], 4),
        )


if __name__ == "__main__":
    main()
