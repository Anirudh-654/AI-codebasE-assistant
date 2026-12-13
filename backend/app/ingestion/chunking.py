
from pathlib import Path

from app.ingestion.code_parser import (
    extract_code_units,
    extract_javascript_code_units,
    extract_typescript_code_units,
    extract_tsx_code_units
)


def chunk_documents(documents: list[dict]) -> list[dict]:

    all_chunks = []
    next_chunk_id = 1

    for document in documents:

        file_path = document["file_path"]
        content = document["content"]

        extension = Path(file_path).suffix.lower()

        # Python
        if extension == ".py":

            chunks = extract_code_units(
                source_code=content,
                language="python",
                file_path=file_path
            )

        # JavaScript and JSX
        elif extension in {".js", ".jsx"}:

            chunks = extract_javascript_code_units(
                source_code=content,
                language="javascript",
                file_path=file_path
            )

        # TypeScript
        elif extension == ".ts":

            chunks = extract_typescript_code_units(
                source_code=content,
                language="typescript",
                file_path=file_path
            )

        # TypeScript + JSX
        elif extension == ".tsx":

            chunks = extract_tsx_code_units(
                source_code=content,
                language="tsx",
                file_path=file_path
            )

        else:
            chunks = []

        # Preserve files without extractable code structures
        if not chunks:

            chunks = [{
                "chunk_id": "file_1",
                "file_path": file_path,
                "language": extension.lstrip(".") or "unknown",
                "type": "file",
                "name": Path(file_path).name,
                "parent_id": None,
                "start_byte": 0,
                "end_byte": len(content.encode("utf-8")),
                "start_line": 1,
                "end_line": len(content.splitlines()),
                "code": content
            }]

        # Generate globally unique IDs
        id_mapping = {}

        for chunk in chunks:

            old_id = chunk["chunk_id"]
            new_id = f"chunk_{next_chunk_id}"

            id_mapping[old_id] = new_id
            next_chunk_id += 1

        # Update IDs and parent references
        for chunk in chunks:

            old_parent_id = chunk["parent_id"]

            chunk["chunk_id"] = id_mapping[chunk["chunk_id"]]

            if old_parent_id is not None:
                chunk["parent_id"] = id_mapping[old_parent_id]

            all_chunks.append(chunk)

    return all_chunks
