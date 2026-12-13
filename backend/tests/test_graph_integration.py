
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search

repository = process_repository("repositories/flask")

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

query = (
    "Explain Flask's HTTP request lifecycle, including "
    "the WSGI application entry point wsgi_app, "
    "dispatch_request, and full_dispatch_request."
)

results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=8,
    include_graph_context=True,
    dependency_graph=dependency_graph,
    graph_depth=2,
    graph_limit=20
)

print("\n========== HYBRID GRAPHRAG INTEGRATION ==========")

for rank, result in enumerate(results, start=1):
    print(f"\nRank: {rank}")
    print("Chunk ID:", result["chunk_id"])
    print("Name:", result["name"])
    print("File:", result["file_path"])
    print("Reranker score:", result.get("reranker_score"))
    print("Graph distance:", result.get("graph_distance"))

expected_ids = {
    "chunk_521",
    "chunk_506",
    "chunk_507"
}

retrieved_ids = {
    result["chunk_id"]
    for result in results
}

print("\n========== SUMMARY ==========")
print("Expected chunks found:", len(expected_ids & retrieved_ids))
print("Expected chunks:", len(expected_ids))
print("Missing:", expected_ids - retrieved_ids)
