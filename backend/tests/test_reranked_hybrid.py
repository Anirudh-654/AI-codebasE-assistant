
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search

repository = process_repository("test_repository")
chunks = repository["chunks"]

query = "Which function adds two numbers?"


# Run hybrid search WITHOUT Cross-Encoder
initial_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5,
    rerank=False
)

# Run hybrid search WITH Cross-Encoder
reranked_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5,
    rerank=True
)

print("\n========== BEFORE RERANKING ==========")

for rank, result in enumerate(initial_results, start=1):
    print(
        rank,
        result["name"],
        "RRF Score:",
        round(result["rrf_score"], 6)
    )

print("\n========== AFTER RERANKING ==========")

for rank, result in enumerate(reranked_results, start=1):
    print(
        rank,
        result["name"],
        "Cross-Encoder Score:",
        round(result["reranker_score"], 4)
    )
