
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search


# ============================================================
# 1. PROCESS REPOSITORY
# ============================================================

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]
dependency_graph = repository_data["dependency_graph"]


# ============================================================
# 2. EVALUATION DATASET USING UNIQUE CHUNK IDS
# ============================================================

evaluation_dataset = [
    {
        "query": "Where is addition implemented?",
        "relevant": ["chunk_4"]
    },
    {
        "query": "Where is multiplication implemented?",
        "relevant": ["chunk_5"]
    },
    {
        "query": "Which function does multiply call to calculate the product?",
        "relevant": ["chunk_3"]
    },
    {
        "query": "Which function is imported by App from utils?",
        "relevant": ["chunk_5"]
    },
]


# ============================================================
# 3. EVALUATION METRICS
# ============================================================

def recall_at_k(results, relevant, k=5):

    retrieved_ids = {
        result["chunk_id"]
        for result in results[:k]
    }

    relevant_ids = set(relevant)

    if not relevant_ids:
        return 0.0

    return len(
        retrieved_ids.intersection(relevant_ids)
    ) / len(relevant_ids)


def reciprocal_rank(results, relevant, k=5):

    relevant_ids = set(relevant)

    for rank, result in enumerate(results[:k], start=1):

        if result["chunk_id"] in relevant_ids:
            return 1.0 / rank

    return 0.0


# ============================================================
# 4. EVALUATE BOTH RETRIEVAL APPROACHES
# ============================================================

baseline_recall = []
baseline_rr = []

graph_recall = []
graph_rr = []


for index, item in enumerate(evaluation_dataset, start=1):

    query = item["query"]
    relevant = item["relevant"]

    print("\n" + "=" * 65)
    print(f"QUERY {index}: {query}")
    print("Relevant chunk IDs:", relevant)
    print("=" * 65)

    # --------------------------------------------------------
    # Baseline Hybrid Search
    # --------------------------------------------------------

    baseline_results = hybrid_search(
        query=query,
        chunks=chunks,
        limit=5,
        rerank=False
    )

    # --------------------------------------------------------
    # Hybrid + Graph Retrieval
    # --------------------------------------------------------

    graph_results = hybrid_search(
        query=query,
        chunks=chunks,
        limit=5,
        rerank=False,
        include_graph_context=True,
        dependency_graph=dependency_graph,
        graph_depth=2,
        graph_similarity_threshold=0.40,
        graph_limit=5
    )

    # --------------------------------------------------------
    # Calculate metrics
    # --------------------------------------------------------

    baseline_recall_value = recall_at_k(
        baseline_results,
        relevant,
        k=5
    )

    baseline_rr_value = reciprocal_rank(
        baseline_results,
        relevant,
        k=5
    )

    graph_recall_value = recall_at_k(
        graph_results,
        relevant,
        k=5
    )

    graph_rr_value = reciprocal_rank(
        graph_results,
        relevant,
        k=5
    )

    # Store metrics
    baseline_recall.append(baseline_recall_value)
    baseline_rr.append(baseline_rr_value)

    graph_recall.append(graph_recall_value)
    graph_rr.append(graph_rr_value)

    # --------------------------------------------------------
    # Display results
    # --------------------------------------------------------

    print("\nBaseline Hybrid Results:")

    for rank, result in enumerate(baseline_results[:5], start=1):
        print(
            rank,
            result["chunk_id"],
            "|",
            result["name"],
            "|",
            result["file_path"]
        )

    print("\nHybrid + Graph Results:")

    for rank, result in enumerate(graph_results[:5], start=1):
        print(
            rank,
            result["chunk_id"],
            "|",
            result["name"],
            "|",
            result["file_path"]
        )

    print("\nMetrics:")

    print(
        "Baseline Recall@5:",
        round(baseline_recall_value, 4)
    )

    print(
        "Graph Recall@5:",
        round(graph_recall_value, 4)
    )

    print(
        "Baseline RR@5:",
        round(baseline_rr_value, 4)
    )

    print(
        "Graph RR@5:",
        round(graph_rr_value, 4)
    )


# ============================================================
# 5. AVERAGE METRICS
# ============================================================

def average(values):

    if not values:
        return 0.0

    return sum(values) / len(values)


baseline_recall_avg = average(baseline_recall)
baseline_mrr = average(baseline_rr)

graph_recall_avg = average(graph_recall)
graph_mrr = average(graph_rr)


# ============================================================
# 6. FINAL COMPARISON
# ============================================================

print("\n" + "=" * 65)
print("FINAL GRAPH RETRIEVAL EVALUATION")
print("=" * 65)

print("\nBaseline Hybrid Search:")
print("Recall@5:", round(baseline_recall_avg, 4))
print("MRR@5:", round(baseline_mrr, 4))

print("\nHybrid + Graph Retrieval:")
print("Recall@5:", round(graph_recall_avg, 4))
print("MRR@5:", round(graph_mrr, 4))


# ============================================================
# 7. IMPROVEMENT
# ============================================================

print("\n" + "=" * 65)
print("GRAPH RETRIEVAL IMPROVEMENT")
print("=" * 65)

print(
    "Recall@5 difference:",
    round(graph_recall_avg - baseline_recall_avg, 4)
)

print(
    "MRR@5 difference:",
    round(graph_mrr - baseline_mrr, 4)
)
