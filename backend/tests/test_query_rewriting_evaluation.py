
from app.ingestion.repository_pipeline import process_repository
from app.evaluation.evaluation_dataset import EVALUATION_DATASET
from app.evaluation.metrics import recall_at_k, reciprocal_rank

from app.vector_store.hybrid_search import (
    hybrid_search,
    rewritten_hybrid_search
)

repository = process_repository("test_repository")
chunks = repository["chunks"]

systems = {
    "Hybrid Search": [],
    "Rewritten Hybrid Search": []
}

for test_case in EVALUATION_DATASET:

    query = test_case["query"]
    relevant = test_case["relevant_chunks"]

    print("\nQuery:", query)

    # Ordinary hybrid retrieval
    normal_results = hybrid_search(
        query=query,
        chunks=chunks,
        limit=5,
        rerank=False
    )

    # Rewritten hybrid retrieval
    rewritten_results = rewritten_hybrid_search(
        query=query,
        chunks=chunks,
        limit=5
    )

    result_sets = {
        "Hybrid Search": normal_results,
        "Rewritten Hybrid Search": rewritten_results
    }

    for name, results in result_sets.items():

        recall = recall_at_k(results, relevant, k=3)
        rr = reciprocal_rank(results, relevant)

        systems[name].append({
            "recall": recall,
            "rr": rr
        })


print("\n========== QUERY REWRITING EVALUATION ==========")

for name, scores in systems.items():

    mean_recall = sum(
        item["recall"] for item in scores
    ) / len(scores)

    mrr = sum(
        item["rr"] for item in scores
    ) / len(scores)

    print("\nSystem:", name)
    print("Mean Recall@3:", round(mean_recall, 4))
    print("MRR:", round(mrr, 4))
