
from pprint import pprint

from app.ingestion.import_extractor import (
    extract_document_imports
)


documents = [
    {
        "file_path": "app.py",
        "content": """
from math_utils import calculate

def multiply(a, b):
    return calculate(a, b)
"""
    },
    {
        "file_path": "math_utils.py",
        "content": """
def calculate(a, b):
    return a * b
"""
    },
    {
        "file_path": "calculator.py",
        "content": """
def calculate(a, b):
    return a + b
"""
    }
]

imports = extract_document_imports(documents)

print("Extracted imports:")
pprint(imports)
