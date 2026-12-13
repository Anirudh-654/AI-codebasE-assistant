
from app.ingestion.module_resolver import resolve_javascript_import

repo_root = "test_repository"

test_cases = [
    ("App.jsx", "./utils"),
    ("App.jsx", "react"),
    ("App.jsx", "./missing"),
]

for source_file, import_path in test_cases:

    result = resolve_javascript_import(
        source_file=source_file,
        import_path=import_path,
        repo_root=repo_root
    )

    print(
        f"{source_file} imports {import_path} -> {result}"
    )
