
from pprint import pprint

from app.graph.function_resolver import (
    resolve_all_function_calls
)


chunks = [
    {
        "chunk_id": "chunk_1",
        "file_path": "calculator.py",
        "type": "function",
        "name": "calculate",
        "parent_id": None
    },
    {
        "chunk_id": "chunk_2",
        "file_path": "app.py",
        "type": "function",
        "name": "multiply",
        "parent_id": None
    }
]

calls = [
    {
        "file_path": "app.py",
        "caller": "multiply",
        "called_name": "calculate",
        "called_expression": "calculate"
    }
]

resolved = resolve_all_function_calls(
    calls,
    chunks
)

print("Resolved calls:")
pprint(resolved)
