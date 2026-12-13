
import subprocess
from pathlib import Path
from urllib.parse import urlparse


# Directory where repositories will be stored
REPOSITORY_DIR = Path(__file__).resolve().parents[2] / "data" / "repositories"


def clone_repository(repo_url: str, repository_id: str | None = None) -> str:

    # Validate the URL
    parsed_url = urlparse(repo_url)

    if parsed_url.hostname not in {"github.com", "www.github.com"}:
        raise ValueError("Only GitHub repository URLs are supported.")

    # Extract repository name
    repo_name = parsed_url.path.strip("/").removesuffix(".git")

    parts = repo_name.split("/")

    if len(parts) != 2 or not all(parts):
        raise ValueError("Invalid GitHub repository URL.")

    repo_name = parts[1]

    # Create repository storage directory
    REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)

    # Use an opaque ID so two owners can index repositories with the same name.
    local_path = REPOSITORY_DIR / (repository_id or repo_name)

    # Prevent accidental overwriting
    if local_path.exists():
        raise FileExistsError(
            f"Repository already exists: {local_path}"
        )

    # Clone repository
    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, str(local_path)],
            check=True,
            capture_output=True,
            text=True,
            timeout=300
        )

        return str(local_path.resolve())

    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Git clone failed: {error.stderr}"
        ) from error

    except subprocess.TimeoutExpired as error:
        raise RuntimeError("Repository cloning timed out.") from error
