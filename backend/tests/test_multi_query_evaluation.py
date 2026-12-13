
from app.evaluation.retrieval_metrics import (
    evaluate_multiple_queries
)

query_results = [
    {
        "retrieved_ids": ["chunk_1", "chunk_2", "chunk_3"],
        "relevant_ids": ["chunk_2"]
    },
    {
        "retrieved_ids": ["chunk_4", "chunk_5", "chunk_6"],
        "relevant_ids": ["chunk_6"]
    },
    {
        "retrieved_ids": ["chunk_8", "chunk_9", "chunk_10"],
        "relevant_ids": ["chunk_7"]
    }
]

metrics = evaluate_multiple_queries(
    query_results,
    k=3
)

print("Multi-query Evaluation")
print("=====================")
print("Average Recall@3:", metrics["recall_at_k"])
print("Average MRR@3:", metrics["mrr_at_k"])
