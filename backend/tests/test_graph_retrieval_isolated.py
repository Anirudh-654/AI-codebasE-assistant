
from app.ingestion.repository_pipeline import process_repository
from app.graph.graph_traversal import build_bidirectional_graph
from app.graph.graph_retrieval import graph_retrieve


# Step 1: Process the repository
repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]
dependency_graph = repository_data["dependency_graph"]


# Step 2: Build the bidirectional dependency graph
graph = build_bidirectional_graph(dependency_graph)


# Step 3: Retrieve only the app.py chunk
initial_chunk = next(
    chunk for chunk in chunks
    if chunk["name"] == "app.py"
)

initial_results = [initial_chunk]


print("\n========== INITIAL RESULTS ==========")

for chunk in initial_results:
    print(
        chunk["name"],
        "|",
        chunk["file_path"]
    )


# Step 4: Expand results using graph retrieval
expanded_results = graph_retrieve(
    retrieved_chunks=initial_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=1
)


print("\n========== GRAPH-EXPANDED RESULTS ==========")

for chunk in expanded_results:
    print(
        chunk["name"],
        "|",
        chunk["file_path"]
    )


# Step 5: Compare results
print("\n========== COMPARISON ==========")

print("Initial count:", len(initial_results))
print("Expanded count:", len(expanded_results))

print(
    "Additional chunks:",
    len(expanded_results) - len(initial_results)
)
