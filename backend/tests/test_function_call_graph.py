
from pprint import pprint

from app.ingestion.chunking import chunk_documents
from app.ingestion.import_extractor import extract_document_imports
from app.ingestion.call_extractor import extract_document_calls
from app.graph.function_resolver import resolve_all_function_calls
from app.graph.function_call_graph import build_function_call_graph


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

# Generate chunks
chunks = chunk_documents(documents)

# Extract imports and calls
imports = extract_document_imports(documents)
calls = extract_document_calls(documents)

# Resolve function calls
resolved_calls = resolve_all_function_calls(
    calls=calls,
    chunks=chunks,
    imports=imports
)

print("Resolved calls:")
pprint(resolved_calls)

# Build function-call graph
function_graph = build_function_call_graph(
    resolved_calls=resolved_calls,
    chunks=chunks
)

print("\nFunction Call Graph:")
pprint(function_graph)

print("\nTotal function-call edges:", function_graph["total_edges"])
