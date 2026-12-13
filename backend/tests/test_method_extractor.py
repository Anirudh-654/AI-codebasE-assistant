
from app.ingestion.code_parser import extract_methods

code = """
class Calculator:

    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b
"""

methods = extract_methods(code)

print("Total methods:", len(methods))

for method in methods:

    print("\nClass:", method["class_name"])
    print("Method:", method["method_name"])
    print("Start:", method["start_byte"])
    print("End:", method["end_byte"])

    print("\nMethod code:")
    print(method["code"])
    print("--------------------")

