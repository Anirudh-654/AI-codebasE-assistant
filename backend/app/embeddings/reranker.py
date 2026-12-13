
from sentence_transformers import CrossEncoder
from functools import lru_cache


MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Load the Cross-Encoder model.
@lru_cache
def get_reranker_model() -> CrossEncoder:
    """Defer the model download/load until reranking is actually requested."""
    return CrossEncoder(MODEL_NAME)


def rerank_results(
    query: str,
    results: list[dict],
    limit: int = 5
) -> list[dict]:

    if not results or limit <= 0:
        return []

    # Prepare query-code pairs.
    pairs = []

    for result in results:
        code = result.get("code", "")

        metadata = (
            f"Name: {result.get('name', '')}\n"
            f"Type: {result.get('type', '')}\n"
            f"File: {result.get('file_path', '')}\n"
        )

        document = metadata + code

        pairs.append((query, document))

    # Predict relevance scores.
    scores = get_reranker_model().predict(pairs)

    # Attach scores to corresponding results.
    reranked_results = []

    for result, score in zip(results, scores):
        updated_result = result.copy()
        updated_result["reranker_score"] = float(score)

        reranked_results.append(updated_result)

    # Sort by Cross-Encoder relevance score.
    reranked_results.sort(
        key=lambda item: item["reranker_score"],
        reverse=True
    )

    return reranked_results[:limit]
