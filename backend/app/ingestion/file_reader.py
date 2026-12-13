
from pathlib import Path


def read_repository_files(
    file_paths: list[Path],
    max_file_bytes: int | None = None,
) -> list[dict]:

    documents = []

    for file_path in file_paths:

        try:
            if (
                max_file_bytes is not None
                and file_path.stat().st_size > max_file_bytes
            ):
                print(
                    f"Skipping oversized file ({file_path.stat().st_size} bytes): "
                    f"{file_path}"
                )
                continue

            # Read file as bytes first
            raw_content = file_path.read_bytes()

            # Skip binary files
            if b"\x00" in raw_content:
                print(f"Skipping binary file: {file_path}")
                continue

            # Decode file content
            content = raw_content.decode("utf-8")

            # Skip empty files
            if not content.strip():
                print(f"Skipping empty file: {file_path}")
                continue

            # Store file path and content
            documents.append({
                "file_path": str(file_path),
                "content": content
            })

        except UnicodeDecodeError:
            print(f"Skipping non-UTF-8 file: {file_path}")

        except OSError as error:
            print(f"Could not read {file_path}: {error}")

    return documents

