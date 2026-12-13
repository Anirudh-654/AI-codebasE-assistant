
from app.ingestion.repository_pipeline import process_repository

REPOSITORY_PATH = "repositories/flask"

repository = process_repository(REPOSITORY_PATH)
chunks = repository["chunks"]

# Search terms for each evaluation question
evaluation_queries = {
    "Flask application creation": [
        "flask",
        "create_app",
        "__init__",
        "app ="
    ],
    "HTTP request handling": [
        "wsgi_app",
        "full_dispatch_request",
        "dispatch_request",
        "handle_request",
        "request"
    ],
    "Route registration": [
        "add_url_rule",
        "route",
        "url_rule",
        "register"
    ]
}

for query_name, keywords in evaluation_queries.items():

    print("\n" + "=" * 80)
    print("QUERY:", query_name)
    print("=" * 80)

    matches = []

    for chunk in chunks:
        searchable_text = (
            chunk["name"] + " " +
            chunk["file_path"] + " " +
            chunk["code"]
        ).lower()

        score = sum(
            1 for keyword in keywords
            if keyword.lower() in searchable_text
        )

        if score > 0:
            matches.append((score, chunk))

    matches.sort(
        key=lambda item: item[0],
        reverse=True
    )

    for score, chunk in matches[:8]:
        print("\n" + "-" * 60)
        print("Match score:", score)
        print("Chunk ID:", chunk["chunk_id"])
        print("Name:", chunk["name"])
        print("Type:", chunk["type"])
        print("File:", chunk["file_path"])
        print(
            "Lines:",
            chunk["start_line"],
            "-",
            chunk["end_line"]
        )
        print("\nCode:")
        print(chunk["code"][:1800])
