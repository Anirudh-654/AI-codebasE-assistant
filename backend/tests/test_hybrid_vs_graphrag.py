
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search
from app.evaluation.retrieval_metrics import (
    evaluate_multiple_queries,
    evaluate_retrieval
)


REPOSITORY_PATH = "repositories/flask"
K = 5


# 1. Process repository
repository = process_repository(REPOSITORY_PATH)

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]


# 2. Evaluation queries and ground truth
evaluation_queries = [
    {
        "query": "How does the Flask application get created?",
        "relevant_ids": [
            "chunk_487",
            "chunk_489"
        ]
    },
    {
        "query": "How does Flask handle HTTP requests?",
        "relevant_ids": [
            "chunk_521",
            "chunk_506",
            "chunk_507"
        ]
    },
    {
        "query": "How does Flask register routes?",
        "relevant_ids": [
            "chunk_814",
            "chunk_836"
        ]
    }
]


# 3. Store evaluation results
baseline_results = []
graphrag_results = []


# 4. Run retrieval for every query
for item in evaluation_queries:

    query = item["query"]
    relevant_ids = item["relevant_ids"]

    print("\n" + "=" * 80)
    print("QUERY:", query)
    print("EXPECTED RELEVANT CHUNKS:", relevant_ids)

    # Baseline Hybrid Search
    baseline = hybrid_search(
        query=query,
        chunks=chunks,
        limit=K,
        include_graph_context=False
    )

    # Hybrid Search + GraphRAG
    graph = hybrid_search(
        query=query,
        chunks=chunks,
        limit=K,
        include_graph_context=True,
        dependency_graph=dependency_graph,
        function_call_graph=None,
        graph_depth=2,
        graph_similarity_threshold=0.0,
        graph_limit=K
    )

    baseline_ids = [
        result["chunk_id"] for result in baseline
    ]

    graphrag_ids = [
        result["chunk_id"] for result in graph
    ]

    # Save results for aggregate evaluation
    baseline_results.append({
        "retrieved_ids": baseline_ids,
        "relevant_ids": relevant_ids
    })

    graphrag_results.append({
        "retrieved_ids": graphrag_ids,
        "relevant_ids": relevant_ids
    })

    # Individual query metrics
    baseline_query_metrics = evaluate_retrieval(
        baseline_ids, relevant_ids, K
    )

    graphrag_query_metrics = evaluate_retrieval(
        graphrag_ids, relevant_ids, K
    )

    # Display baseline results
    print("\n--- BASELINE HYBRID SEARCH ---")

    for rank, result in enumerate(baseline, start=1):
        chunk_id = result["chunk_id"]
        status = "HIT" if chunk_id in relevant_ids else "MISS"

        print(
            f"Rank {rank}: {chunk_id} | "
            f"{result['name']} | {status}"
        )
        print("File:", result["file_path"])

    print("Baseline Recall@5:",
          baseline_query_metrics["recall_at_k"])

    print("Baseline MRR@5:",
          baseline_query_metrics["mrr_at_k"])

    # Display GraphRAG results
    print("\n--- GRAPHRAG ---")

    for rank, result in enumerate(graph, start=1):
        chunk_id = result["chunk_id"]
        status = "HIT" if chunk_id in relevant_ids else "MISS"

        print(
            f"Rank {rank}: {chunk_id} | "
            f"{result['name']} | {status}"
        )
        print("File:", result["file_path"])

        if "graph_distance" in result:
            print("Graph distance:", result["graph_distance"])

    print("GraphRAG Recall@5:",
          graphrag_query_metrics["recall_at_k"])

    print("GraphRAG MRR@5:",
          graphrag_query_metrics["mrr_at_k"])


# 5. Calculate overall metrics
baseline_metrics = evaluate_multiple_queries(
    baseline_results,
    k=K
)

graphrag_metrics = evaluate_multiple_queries(
    graphrag_results,
    k=K
)


# 6. Final comparison
print("\n" + "=" * 80)
print("========== FINAL RETRIEVAL COMPARISON ==========")

print("\nBASELINE HYBRID SEARCH")
print("Average Recall@5:",
      baseline_metrics["recall_at_k"])
print("Average MRR@5:",
      baseline_metrics["mrr_at_k"])

print("\nHYBRID SEARCH + GRAPHRAG")
print("Average Recall@5:",
      graphrag_metrics["recall_at_k"])
print("Average MRR@5:",
      graphrag_metrics["mrr_at_k"])

print("\n========== IMPROVEMENT ==========")

print(
    "Recall improvement:",
    graphrag_metrics["recall_at_k"]
    - baseline_metrics["recall_at_k"]
)

print(
    "MRR improvement:",
    graphrag_metrics["mrr_at_k"]
    - baseline_metrics["mrr_at_k"]
)
