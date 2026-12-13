
from pprint import pprint

from app.ingestion.repository_pipeline import process_repository
from app.graph.graph_traversal import build_bidirectional_graph

repository = process_repository("repositories/flask")

chunks = repository["chunks"]
dependency_graph = repository["dependency_graph"]

graph = build_bidirectional_graph(dependency_graph)

print("\n========== DEPENDENCY EDGE EXAMPLE ==========")
pprint(dependency_graph["edges"][:5])

print("\n========== GRAPH KEY EXAMPLE ==========")

for key in list(graph.keys())[:5]:
    print("KEY:", repr(key))
    print("NEIGHBORS:", list(graph[key])[:5])

print("\n========== CHUNK PATH EXAMPLE ==========")

for chunk in chunks[:5]:
    print(
        "CHUNK:",
        chunk["chunk_id"],
        "PATH:",
        repr(chunk["file_path"])
    )

print("\n========== ORIGINAL RESULT PATH MATCHING ==========")

from app.vector_store.hybrid_search import hybrid_search

results = hybrid_search(
    query="How does Flask handle HTTP requests?",
    chunks=chunks,
    limit=5
)

for result in results:

    path = result["file_path"].replace("\\", "/")

    print("\nChunk:", result["chunk_id"])
    print("Path:", path)
    print("Exact graph key match:", path in graph)

    matching_keys = [
        key for key in graph
        if path.endswith(key) or key.endswith(path)
    ]

    print("Suffix matches:", matching_keys[:5])
