from app.ingestion.repository_pipeline import process_repository

repository_data = process_repository("test_repository")

dependency_graph = repository_data["dependency_graph"]

print("\n========== DEPENDENCY GRAPH ==========")

print("\nTotal edges:", dependency_graph["total_edges"])
print("Total unresolved:", dependency_graph["total_unresolved"])

print("\n========== RESOLVED EDGES ==========")

for edge in dependency_graph["edges"]:
    print(edge)

print("\n========== UNRESOLVED IMPORTS ==========")

for item in dependency_graph["unresolved"]:
    print(item)