
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.hybrid_search import hybrid_search
from app.graph.graph_traversal import build_bidirectional_graph
from app.graph.graph_retrieval import graph_retrieve


repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]
dependency_graph = repository_data["dependency_graph"]

graph = build_bidirectional_graph(dependency_graph)

query = "Where is the addition of two numbers implemented?"

# First, retrieve using hybrid search.
normal_results = hybrid_search(
    query=query,
    chunks=chunks,
    limit=5
)

print("\n========== NORMAL HYBRID SEARCH ==========")

for result in normal_results:
    print(result["name"], "|", result["file_path"])

# Then expand using graph relationships.
graph_results = graph_retrieve(
    retrieved_chunks=normal_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=1
)

print("\n========== GRAPH-EXPANDED RESULTS ==========")

for result in graph_results:
    print(result["name"], "|", result["file_path"])

print("\nNormal result count:", len(normal_results))
print("Graph result count:", len(graph_results))
