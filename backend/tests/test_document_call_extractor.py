
from pprint import pprint

from app.ingestion.call_extractor import (
    extract_document_calls
)


documents = [
    {
        "file_path": "calculator.py",
        "content": """
def calculate(a, b):
    return a * b

def multiply(a, b):
    return calculate(a, b)
"""
    },
    {
        "file_path": "calculator.js",
        "content": """
function calculate(a, b) {
    return a * b;
}

function multiply(a, b) {
    return calculate(a, b);
}
"""
    },
    {
        "file_path": "calculator.ts",
        "content": """
function calculate(a: number, b: number): number {
    return a * b;
}

function multiply(a: number, b: number): number {
    return calculate(a, b);
}
"""
    },
    {
        "file_path": "Widget.tsx",
        "content": """
const Widget = () => {
    const result = calculate(10, 20);
    return <div>{result}</div>;
};
"""
    }
]


calls = extract_document_calls(documents)

print("\nTotal calls extracted:", len(calls))

pprint(calls)

print("\nCalls grouped by file:")

for call in calls:
    print(
        call["file_path"],
        "|",
        call["caller"],
        "->",
        call["called_name"]
    )
