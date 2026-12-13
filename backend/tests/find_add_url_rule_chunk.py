
from app.ingestion.repository_pipeline import process_repository

repository = process_repository("repositories/flask")

for chunk in repository["chunks"]:
    if (
        chunk["name"] == "add_url_rule"
        and "sansio/app.py" in chunk["file_path"].replace("\\", "/")
    ):
        print("\nChunk ID:", chunk["chunk_id"])
        print("Name:", chunk["name"])
        print("File:", chunk["file_path"])
        print("Lines:", chunk["start_line"], "-", chunk["end_line"])
        print("\nCode:")
        print(chunk["code"])
