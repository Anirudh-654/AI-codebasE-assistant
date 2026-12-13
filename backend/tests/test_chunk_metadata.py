
from app.ingestion.code_parser import extract_code_units

code = """
def calculate_total(a, b):
    return a + b


class Calculator:

    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b
"""

chunks = extract_code_units(
    source_code=code,
    language="python",
    file_path="calculator.py"
)

for chunk in chunks:

    print("\n----------------------------")

    print("Chunk ID:", chunk["chunk_id"])
    print("File:", chunk["file_path"])
    print("Language:", chunk["language"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("Parent:", chunk["parent_id"])
    print("Start line:", chunk["start_line"])
    print("End line:", chunk["end_line"])

    print("\nCode:")
    print(chunk["code"])
