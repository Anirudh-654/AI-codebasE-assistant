
from app.ingestion.code_parser import extract_javascript_code_units

code = """
function add(a, b) {
    return a + b;
}

class Calculator {

    subtract(a, b) {
        return a - b;
    }
}
"""

chunks = extract_javascript_code_units(
    source_code=code,
    language="javascript",
    file_path="calculator.js"
)

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n------------------------")

    print("ID:", chunk["chunk_id"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("Parent:", chunk["parent_id"])
    print("File:", chunk["file_path"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])

    print("\nCode:")
    print(chunk["code"])
