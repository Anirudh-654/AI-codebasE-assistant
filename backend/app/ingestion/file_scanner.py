
from pathlib import Path

# File extensions that we want to process
SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".cpp",
    ".c",
    ".h",
    ".hpp",
    ".cs",
    ".go",
    ".rs",
    ".php",
    ".rb",
    ".swift",
    ".kt",
    ".html",
    ".css",
    ".json",
    ".md",
}

# Important files that may not have extensions
SUPPORTED_FILENAMES = {
    "README",
    "LICENSE",
    "DOCKERFILE",
    "MAKEFILE",
}

# Directories that should be ignored
IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",
}

# Credentials and deployment secrets are never ingested, even if a future
# supported extension is added for them.
IGNORED_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "id_rsa",
    "id_ed25519",
}


def scan_repository(repo_path: str, max_files: int | None = None):

    repo_path = Path(repo_path).resolve()

    if not repo_path.exists():
        raise FileNotFoundError("Repository path does not exist.")

    if not repo_path.is_dir():
        raise NotADirectoryError("Provided path is not a directory.")

    source_files = []

    for file_path in repo_path.rglob("*"):

        if not file_path.is_file():
            continue

        try:
            file_path.resolve().relative_to(repo_path)
        except ValueError:
            # A symlink can point outside the repository root.
            continue

        # Get the path relative to the repository
        relative_path = file_path.relative_to(repo_path)

        # Ignore unwanted directories
        if any(
            part in IGNORED_DIRECTORIES
            for part in relative_path.parts[:-1]
        ):
            continue

        if (
            file_path.name.lower() in IGNORED_FILENAMES
            or file_path.name.lower().startswith(".env.")
            or file_path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}
        ):
            continue

        # Include supported extensions or important filenames
        if (
            file_path.suffix.lower() in SUPPORTED_EXTENSIONS
            or file_path.name.upper() in SUPPORTED_FILENAMES
        ):
            source_files.append(file_path)
            if max_files is not None and len(source_files) > max_files:
                raise ValueError(
                    f"Repository exceeds the maximum file count ({max_files})."
                )

    return source_files
