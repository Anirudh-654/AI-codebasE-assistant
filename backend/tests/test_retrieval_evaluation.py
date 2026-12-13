
from app.ingestion.repository_pipeline import process_repository
from app.evaluation.evaluation_dataset import EVALUATION_DATASET

from app.evaluation.metrics import (
    recall_at_k,
    reciprocal_rank
)

from app.vector_store.semantic_search import search_code
from app.vector_store.bm25_search import BM25CodeSearch
from app.vector_store.hybrid_search import hybrid_search


# Load repository
repository = process_repository("test_repository")
chunks = repository["chunks"]

# Initialize BM25 once
bm25_engine = BM25CodeSearch(chunks)

# Store evaluation results
systems = {
    "Semantic Search": [],
    "BM25 Search": [],
    "Hybrid Search": [],
    "Hybrid + Reranker": []
}


for test_case in EVALUATION_DATASET:

    query = test_case["query"]
    relevant = test_case["relevant_chunks"]

    print("\n====================================")
    print("Query:", query)
    print("Expected:", relevant)

    # 1. Semantic Search
    semantic_results = search_code(
        query=query,
        limit=5
    )

    # 2. BM25 Search
    bm25_results = bm25_engine.search(
        query=query,
        limit=5
    )

    # 3. Hybrid Search without reranking
    hybrid_results = hybrid_search(
        query=query,
        chunks=chunks,
        limit=5,
        rerank=False
    )

    # 4. Hybrid Search with reranking
    reranked_results = hybrid_search(
        query=query,
        chunks=chunks,
        limit=5,
        rerank=True
    )

    result_sets = {
        "Semantic Search": semantic_results,
        "BM25 Search": bm25_results,
        "Hybrid Search": hybrid_results,
        "Hybrid + Reranker": reranked_results
    }

    for system_name, results in result_sets.items():

        recall = recall_at_k(results, relevant, k=3)
        rr = reciprocal_rank(results, relevant)

        systems[system_name].append({
            "recall": recall,
            "rr": rr
        })


# Print aggregate evaluation
print("\n\n========== FINAL EVALUATION ==========")

for system_name, scores in systems.items():

    mean_recall = sum(
        item["recall"] for item in scores
    ) / len(scores)

    mrr = sum(
        item["rr"] for item in scores
    ) / len(scores)

    print("\nSystem:", system_name)
    print("Mean Recall@3:", round(mean_recall, 4))
    print("MRR:", round(mrr, 4))
