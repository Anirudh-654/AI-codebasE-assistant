
from app.ingestion.repository_pipeline import process_repository

repo_path = "repositories/Spoon-Knife"

result = process_repository(repo_path)

print("\n========== FINAL RESULT ==========")

print("Repository:", result["repository_path"])
print("Total files:", result["total_files"])
print("Total documents:", result["total_documents"])
print("Total chunks:", result["total_chunks"])

print("\n========== GENERATED CHUNKS ==========")

for chunk in result["chunks"]:

    print("\nChunk ID:", chunk["chunk_id"])
    print("File:", chunk["file_path"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("Parent:", chunk["parent_id"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])
    print("Content preview:", chunk["code"][:150])
