
def recall_at_k(
    retrieved_results: list[dict],
    relevant_chunks: list[str],
    k: int = 5
) -> float:
    """
    Measures how many relevant chunks appear
    in the top K retrieved results.
    """

    if not relevant_chunks:
        return 0.0

    top_k_results = retrieved_results[:k]

    retrieved_names = {
        result["name"]
        for result in top_k_results
    }

    relevant_retrieved = retrieved_names.intersection(
        relevant_chunks
    )

    return len(relevant_retrieved) / len(relevant_chunks)


def reciprocal_rank(
    retrieved_results: list[dict],
    relevant_chunks: list[str]
) -> float:
    """
    Returns the reciprocal rank of the first
    relevant result.
    """

    for rank, result in enumerate(retrieved_results, start=1):

        if result["name"] in relevant_chunks:
            return 1.0 / rank

    return 0.0


def mean_reciprocal_rank(
    all_results: list[list[dict]],
    all_relevant_chunks: list[list[str]]
) -> float:
    """
    Calculates MRR across multiple queries.
    """

    if not all_results:
        return 0.0

    scores = []

    for results, relevant in zip(
        all_results,
        all_relevant_chunks
    ):
        scores.append(
            reciprocal_rank(results, relevant)
        )

    return sum(scores) / len(scores)

