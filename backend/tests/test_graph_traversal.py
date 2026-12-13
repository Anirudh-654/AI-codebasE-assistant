
from app.ingestion.repository_pipeline import process_repository
from app.graph.graph_traversal import (
    build_adjacency_list,
    get_related_files
)

repository_data = process_repository("test_repository")

dependency_graph = repository_data["dependency_graph"]

adjacency_list = build_adjacency_list(dependency_graph)

print("\n========== ADJACENCY LIST ==========")

for source, targets in adjacency_list.items():
    print(source, "->", targets)

print("\n========== BFS RESULTS ==========")

start_file = "test_repository/app.py"

related_files = get_related_files(
    start_file=start_file,
    adjacency_list=adjacency_list,
    max_depth=2
)

print("Starting file:", start_file)

for file in related_files:
    print("Related file:", file)
