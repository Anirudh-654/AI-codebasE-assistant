from app.ingestion.file_scanner import scan_repository
from app.ingestion.file_reader import read_repository_files

repo_path = "repositories/Hello-World"

# Step 1: Discover files
files = scan_repository(repo_path)

print("Files discovered:", len(files))

# Step 2: Read their contents
documents = read_repository_files(files)

print("\nDocuments read:", len(documents))

# Step 3: Display file contents
for document in documents:
    print("\nFile:", document["file_path"])
    print("Content:")
    print(document["content"])