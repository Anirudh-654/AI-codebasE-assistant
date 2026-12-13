
from app.ingestion.clone_repo import clone_repository
from app.ingestion.file_scanner import scan_repository
from app.ingestion.file_reader import read_repository_files
from app.ingestion.chunking import chunk_documents
from app.ingestion.import_extractor import extract_document_imports
from app.ingestion.module_resolver import build_dependency_graph
from app.config import get_settings


def process_repository(repo_path: str) -> dict:

    print("\nStarting repository processing...")

    # Step 1: Discover files
    settings = get_settings()
    files = scan_repository(
        repo_path,
        max_files=settings.max_repository_files,
    )

    print(f"Files discovered: {len(files)}")

    # Step 2: Read file contents
    documents = read_repository_files(
        files,
        max_file_bytes=settings.max_repository_file_bytes,
    )

    print(f"Documents successfully read: {len(documents)}")

    # Step 3: Extract imports
    imports = extract_document_imports(documents)

    print(f"Imports extracted: {len(imports)}")

    # Step 4: Generate code chunks
    chunks = chunk_documents(documents)

    print(f"Chunks generated: {len(chunks)}")

    # Step 5: Build cross-file dependency graph
    dependency_graph = build_dependency_graph(
        imports=imports,
        repo_root=repo_path
    )

    print(
        f"Resolved dependencies: "
        f"{dependency_graph['total_edges']}"
    )

    print(
        f"Unresolved imports: "
        f"{dependency_graph['total_unresolved']}"
    )

    # Step 6: Return complete repository data
    return {
        "repository_path": str(repo_path),
        "total_files": len(files),
        "total_documents": len(documents),
        "total_chunks": len(chunks),
        "total_imports": len(imports),
        "documents": documents,
        "chunks": chunks,
        "imports": imports,
        "dependency_graph": dependency_graph
    }


def ingest_repository(repo_url: str) -> dict:

    print("\nCloning repository...")

    local_path = clone_repository(repo_url)

    print(f"Repository cloned at: {local_path}")

    return process_repository(local_path)
