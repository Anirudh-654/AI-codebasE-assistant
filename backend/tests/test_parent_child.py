from app.ingestion.repository_pipeline import process_repository

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

print("\n========== PARENT-CHILD RELATIONSHIPS ==========")

for chunk in chunks:
    print("\nName:", chunk["name"])
    print("Type:", chunk["type"])
    print("Chunk ID:", chunk["chunk_id"])
    print("Parent ID:", chunk["parent_id"])
    print("File:", chunk["file_path"])