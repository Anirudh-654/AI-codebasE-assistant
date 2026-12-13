
from pprint import pprint

from app.ingestion.chunking import chunk_documents
from app.ingestion.import_extractor import extract_document_imports
from app.ingestion.call_extractor import extract_document_calls
from app.graph.function_resolver import resolve_imported_function_call


# --------------------------------------------------
# 1. Sample repository documents
# --------------------------------------------------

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


# --------------------------------------------------
# 2. Generate chunks
# --------------------------------------------------

chunks = chunk_documents(documents)

print("Total chunks:", len(chunks))


# --------------------------------------------------
# 3. Extract imports
# --------------------------------------------------

imports = extract_document_imports(documents)

print("\nExtracted imports:")
pprint(imports)


# --------------------------------------------------
# 4. Extract function calls
# --------------------------------------------------

calls = extract_document_calls(documents)

print("\nExtracted calls:")
pprint(calls)


# --------------------------------------------------
# 5. Resolve imported function calls
# --------------------------------------------------

print("\nResolved imported calls:")

resolved_count = 0

for call in calls:

    target = resolve_imported_function_call(
        call=call,
        imports=imports,
        chunks=chunks
    )

    if target:

        resolved_count += 1

        print(
            f"{call['file_path']}::{call['caller']} "
            f"-> {target['file_path']}::{target['name']} "
            f"({target['chunk_id']})"
        )

    else:
        print("Unresolved:", call)


# --------------------------------------------------
# 6. Summary
# --------------------------------------------------

print("\nResolution Summary")
print("------------------")
print("Total calls:", len(calls))
print("Resolved calls:", resolved_count)
print("Unresolved calls:", len(calls) - resolved_count)
