
from app.ingestion.repository_pipeline import process_repository
from app.graph.graph_traversal import build_bidirectional_graph

repository_data = process_repository("test_repository")

dependency_graph = repository_data["dependency_graph"]

graph = build_bidirectional_graph(dependency_graph)

print("\n========== BIDIRECTIONAL GRAPH ==========")

for file, neighbors in graph.items():
    print(file, "<->", neighbors)

print("\n========== TEST ==========")

print("Neighbors of app.py:")
print(graph.get("test_repository/app.py", []))

print("\nNeighbors of calculator.py:")
print(graph.get("calculator.py", []))
