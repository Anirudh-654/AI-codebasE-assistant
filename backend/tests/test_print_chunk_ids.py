
from app.ingestion.repository_pipeline import process_repository

repository_data = process_repository("test_repository")

chunks = repository_data["chunks"]

print("\n========== CHUNK ID MAPPING ==========")

for chunk in chunks:
    print(
        "ID:", chunk["chunk_id"],
        "| Name:", chunk["name"],
        "| Type:", chunk["type"],
        "| File:", chunk["file_path"]
    )
