
from app.ingestion.repository_pipeline import process_repository
from app.graph.graph_traversal import build_reverse_adjacency_list

repository_data = process_repository("test_repository")

dependency_graph = repository_data["dependency_graph"]

reverse_graph = build_reverse_adjacency_list(dependency_graph)

print("\n========== REVERSE DEPENDENCIES ==========")

for file, dependents in reverse_graph.items():
    print(file, "<-", dependents)

print("\n========== TEST ==========")

target_file = "calculator.py"

print("Who imports", target_file, "?")

print(reverse_graph.get(target_file, []))
