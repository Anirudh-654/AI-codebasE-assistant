
def recall_at_k(retrieved_ids, relevant_ids, k):
    """
    Fraction of relevant chunks found in the top K results.
    """
    if not relevant_ids:
        return 0.0

    retrieved_top_k = set(retrieved_ids[:k])
    relevant = set(relevant_ids)

    return len(retrieved_top_k & relevant) / len(relevant)


def reciprocal_rank_at_k(retrieved_ids, relevant_ids, k):
    """
    Reciprocal rank of the first relevant result in the top K.
    """
    relevant = set(relevant_ids)

    for rank, chunk_id in enumerate(retrieved_ids[:k], start=1):
        if chunk_id in relevant:
            return 1.0 / rank

    return 0.0


def evaluate_retrieval(retrieved_ids, relevant_ids, k=5):
    """
    Calculate Recall@K and MRR@K for one query.
    """
    return {
        "recall_at_k": recall_at_k(
            retrieved_ids, relevant_ids, k
        ),
        "mrr_at_k": reciprocal_rank_at_k(
            retrieved_ids, relevant_ids, k
        )
    }


def evaluate_multiple_queries(query_results, k=5):
    """
    Evaluate retrieval performance across multiple queries.

    query_results format:
    [
        {
            "retrieved_ids": [...],
            "relevant_ids": [...]
        }
    ]
    """
    total_recall = 0.0
    total_mrr = 0.0

    for result in query_results:
        metrics = evaluate_retrieval(
            result["retrieved_ids"],
            result["relevant_ids"],
            k
        )

        total_recall += metrics["recall_at_k"]
        total_mrr += metrics["mrr_at_k"]

    count = len(query_results)

    if count == 0:
        return {
            "recall_at_k": 0.0,
            "mrr_at_k": 0.0
        }

    return {
        "recall_at_k": total_recall / count,
        "mrr_at_k": total_mrr / count
    }
