
from app.vector_store.hybrid_search import reciprocal_rank_fusion

semantic_results = [
    {"chunk_id": "A", "name": "calculate_total"},
    {"chunk_id": "B", "name": "add"},
    {"chunk_id": "C", "name": "sum_values"}
]

bm25_results = [
    {"chunk_id": "B", "name": "add"},
    {"chunk_id": "C", "name": "sum_values"},
    {"chunk_id": "A", "name": "calculate_total"}
]

results = reciprocal_rank_fusion(
    [semantic_results, bm25_results],
    k=60,
    limit=3
)

print("\n========== RRF RESULTS ==========")

for result in results:
    print(
        result["name"],
        "->",
        round(result["rrf_score"], 6)
    )
