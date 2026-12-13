
from app.ingestion.repository_pipeline import process_repository

from app.graph.graph_traversal import build_bidirectional_graph

from app.graph.graph_retrieval import (
    graph_retrieve,
    rank_graph_chunks_by_relevance
)


# Step 1: Process repository
repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]
dependency_graph = repository_data["dependency_graph"]

# Step 2: Print detailed dependency edges
print("\n========== DEPENDENCY EDGES ==========")

for edge in dependency_graph["edges"]:
    print(f"\nSource: {edge['source_file']}")
    print(f"Target: {edge['target_file']}")
    print(f"Module: {edge['module']}")
    print(f"Symbol: {edge['symbol']}")
    print(f"Import type: {edge['import_type']}")

# Step 3: Print unresolved imports
print("\n========== UNRESOLVED IMPORTS ==========")

for item in dependency_graph["unresolved"]:
    print(item)

# Step 4: Define query
query = "Where is multiplication implemented?"

# Step 5: Select an isolated starting chunk
initial_chunk = next(
    chunk for chunk in chunks
    if chunk["name"] == "App"
)

normal_results = [initial_chunk]

print("\n========== ORIGINAL RESULTS ==========")

for chunk in normal_results:
    print(chunk["name"], "|", chunk["file_path"])

# Step 6: Build bidirectional graph
graph = build_bidirectional_graph(dependency_graph)

print("\n========== GRAPH ADJACENCY LIST ==========")

for file_path, neighbors in graph.items():
    print(file_path, "-->", list(neighbors))

# Step 7: Retrieve connected chunks with depth 2
graph_results = graph_retrieve(
    retrieved_chunks=normal_results,
    all_chunks=chunks,
    graph=graph,
    max_depth=2
)

print("\n========== RAW GRAPH RESULTS ==========")

for chunk in graph_results:
    print(chunk["name"], "|", chunk["file_path"])

# Step 8: Rank additional chunks
ranked_results = rank_graph_chunks_by_relevance(
    query=query,
    graph_results=graph_results,
    original_results=normal_results,
    limit=10,
    similarity_threshold=0.40
)

print("\n========== GRAPH RELEVANCE SCORES ==========")

for chunk in ranked_results:
    print(
        chunk["name"],
        "|",
        chunk["file_path"],
        "| Score:",
        round(chunk["graph_relevance_score"], 4)
    )

# Step 9: Summary
print("\n========== SUMMARY ==========")

print("Original count:", len(normal_results))
print("Raw graph count:", len(graph_results))
print("Additional candidates:", len(ranked_results))
