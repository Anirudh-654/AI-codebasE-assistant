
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

chunks = extract_code_units(code)

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\nChunk ID:", chunk["chunk_id"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("Parent ID:", chunk["parent_id"])
    print("Code:")
    print(chunk["code"])
    print("--------------------------")
