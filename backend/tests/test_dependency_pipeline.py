from app.ingestion.repository_pipeline import process_repository

result = process_repository("test_repository")

print("\n========== IMPORT RESULTS ==========")

for item in result["imports"]:
    print(item)

print("\nTotal imports:", len(result["imports"]))