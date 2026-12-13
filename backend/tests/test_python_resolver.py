
from app.ingestion.module_resolver import resolve_python_import

ROOT = "repositories/flask"

tests = [
    ("tests/test_json_tag.py", "flask.json.tag", "JSONTag"),
    ("tests/test_logging.py", "flask.logging", "default_handler"),
    ("tests/test_reqctx.py", "flask.sessions", "SessionInterface"),
    ("src/flask/json/provider.py", "..sansio.app", "App"),
    ("src/flask/json/tag.py", "..json", "dumps"),
    ("examples/tutorial/tests/conftest.py", "flaskr.db", "get_db"),
]

for source, module, symbol in tests:
    result = resolve_python_import(
        source_file=source,
        import_path=module,
        repo_root=ROOT,
        symbol=symbol
    )

    print(f"\nImport: {module}")
    print(f"Source: {source}")
    print(f"Resolved: {result}")
