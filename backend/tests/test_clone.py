
from app.ingestion.clone_repo import clone_repository

repo_url = "https://github.com/octocat/Hello-World.git"

try:
    path = clone_repository(repo_url)

    print("Repository cloned successfully!")
    print("Local path:", path)

except Exception as error:
    print("Error:", error)
