
from app.ingestion.repository_pipeline import process_repository
from app.retrieval.parent_child import build_parent_lookup

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

parent_lookup = build_parent_lookup(chunks)

print("\n========== PARENT LOOKUP TEST ==========")

for child_id, parent in parent_lookup.items():

    child = next(
        chunk for chunk in chunks
        if chunk["chunk_id"] == child_id
    )

    print("\nChild:", child["name"])
    print("Child ID:", child_id)

    print("Parent:", parent["name"])
    print("Parent ID:", parent["chunk_id"])

print("\nTotal parent-child relationships:", len(parent_lookup))
