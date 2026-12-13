from app.ingestion.file_scanner import scan_repository

repo_path = "repositories/Hello-World"

files = scan_repository(repo_path)

print("Total source files found:", len(files))

for file in files:
    print(file)
    