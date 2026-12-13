
from app.ingestion.code_parser import extract_typescript_code_units

code = """
interface User {
    name: string;
    age: number;
}

type UserID = string;

function getUser(): User {
    return {
        name: "Anirudh",
        age: 24
    };
}
"""

chunks = extract_typescript_code_units(
    source_code=code,
    language="typescript",
    file_path="user.ts"
)

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n------------------------")

    print("ID:", chunk["chunk_id"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("File:", chunk["file_path"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])

    print("\nCode:")
    print(chunk["code"])
