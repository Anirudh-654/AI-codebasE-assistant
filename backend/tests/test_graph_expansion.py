
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import (
    hybrid_search,
    calculate_file_graph_distances
)

REPOSITORY_PATH = "repositories/flask"

repository = process_repository(REPOSITORY_PATH)

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

query = "How does Flask handle HTTP requests?"

results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5,
    include_graph_context=False
)

graph_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5,
    include_graph_context=True,
    dependency_graph=dependency_graph,
    function_call_graph=None,
    graph_depth=2,
    graph_similarity_threshold=0.0,
    graph_limit=10
)

distances = calculate_file_graph_distances(
    results=results,
    chunks=chunks,
    dependency_graph=dependency_graph,
    max_depth=2
)

original_ids = {
    result["chunk_id"] for result in results
}

graph_ids = {
    result["chunk_id"] for result in graph_results
}

print("\n========== GRAPH EXPANSION ANALYSIS ==========")

print("\nOriginal retrieval chunks:")

for result in results:
    print(
        result["chunk_id"],
        result["name"],
        result["file_path"]
    )

print("\nNew graph-discovered chunks:")

new_ids = graph_ids - original_ids

for result in graph_results:
    if result["chunk_id"] in new_ids:
        print(
            result["chunk_id"],
            result["name"],
            result["file_path"],
            "Distance:",
            result.get("graph_distance")
        )

print("\nOriginal chunks:", len(original_ids))
print("Graph results:", len(graph_ids))
print("New graph candidates:", len(new_ids))

print("\n========== DISTANCE DISTRIBUTION ==========")

for distance in sorted(set(distances.values())):
    count = sum(
        1 for value in distances.values()
        if value == distance
    )
    print(f"Distance {distance}: {count} chunks")
