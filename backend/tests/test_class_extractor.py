
from app.ingestion.code_parser import extract_classes

code = """
class Calculator:

    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b
"""

classes = extract_classes(code)

print("Total classes:", len(classes))

for item in classes:

    print("\nType:", item["type"])
    print("Start:", item["start_byte"])
    print("End:", item["end_byte"])

    print("\nExtracted class:")
    print(item["code"])
