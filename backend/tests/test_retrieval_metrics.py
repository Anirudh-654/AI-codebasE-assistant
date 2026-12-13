
from app.evaluation.retrieval_metrics import (
    recall_at_k,
    reciprocal_rank_at_k,
    evaluate_retrieval
)

retrieved = [
    "chunk_5",
    "chunk_2",
    "chunk_8",
    "chunk_1",
    "chunk_3"
]

relevant = ["chunk_2", "chunk_1", "chunk_7"]

print("Recall@5:", recall_at_k(retrieved, relevant, 5))
print("MRR@5:", reciprocal_rank_at_k(retrieved, relevant, 5))

print("\nComplete evaluation:")
print(evaluate_retrieval(retrieved, relevant, k=5))
