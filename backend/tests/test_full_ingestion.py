
from app.ingestion.repository_pipeline import ingest_repository

repo_url = "https://github.com/octocat/Spoon-Knife.git"

try:
    result = ingest_repository(repo_url)

    print("\n========== FINAL RESULT ==========")

    print("Repository:", result["repository_path"])
    print("Total files:", result["total_files"])
    print("Total documents:", result["total_documents"])

    for document in result["documents"][:5]:
        print("\nFile:", document["file_path"])
        print("Content preview:")
        print(document["content"][:200])

except Exception as error:
    print("Ingestion failed:", error)
