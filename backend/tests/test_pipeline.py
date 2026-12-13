
from app.ingestion.repository_pipeline import process_repository

repo_path = "repositories/Hello-World"

result = process_repository(repo_path)

print("\n========== INGESTION RESULT ==========")

print("Repository:", result["repository_path"])
print("Total files:", result["total_files"])
print("Total documents:", result["total_documents"])

print("\n========== DOCUMENT CONTENTS ==========")

for document in result["documents"]:
    print("\nFile:", document["file_path"])
    print("Content:", document["content"])
