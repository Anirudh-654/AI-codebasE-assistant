
from pprint import pprint

from app.ingestion.call_extractor import (
    extract_python_calls
)


source_code = """
def calculate(a, b):
    return a * b

def multiply(a, b):
    result = calculate(a, b)
    return result

class Calculator:
    def add(self, a, b):
        return calculate(a, b)
"""

calls = extract_python_calls(
    source_code,
    file_path="calculator.py"
)

pprint(calls)

js_source = """
function calculate(a, b) {
    return a * b;
}

function multiply(a, b) {
    return calculate(a, b);
}

const divide = (a, b) => {
    return calculate(a, b);
};
"""

from app.ingestion.code_parser import parse_code

tree = parse_code(js_source, "javascript")

def show_call_nodes(node):
    if node.type == "call_expression":
        print(
            "Call expression:",
            js_source[node.start_byte:node.end_byte]
        )

    for child in node.children:
        show_call_nodes(child)

show_call_nodes(tree.root_node)

def print_ast(node, source, depth=0):
    text = source[node.start_byte:node.end_byte]

    print(
        "  " * depth,
        f"{node.type} -> {text[:60]!r}"
    )

    for child in node.children:
        print_ast(child, source, depth + 1)


print_ast(tree.root_node, js_source)

from app.ingestion.call_extractor import (
    extract_javascript_calls
)

js_calls = extract_javascript_calls(
    js_source,
    file_path="calculator.js"
)

print("\nJavaScript calls:")
from pprint import pprint
pprint(js_calls)

js_class_source = """
class Calculator {
    calculate(a, b) {
        return a * b;
    }

    multiply(a, b) {
        return this.calculate(a, b);
    }
}
"""

class_calls = extract_javascript_calls(
    js_class_source,
    file_path="calculator.js"
)

print("\nJavaScript class calls:")
pprint(class_calls)

ts_source = """
function calculate(a: number, b: number): number {
    return a * b;
}

function multiply(a: number, b: number): number {
    return calculate(a, b);
}

const divide = (a: number, b: number): number => {
    return calculate(a, b);
};
"""

ts_tree = parse_code(ts_source, "typescript")

print("\nTypeScript call nodes:")

def show_ts_calls(node):
    if node.type == "call_expression":
        print(
            ts_source[node.start_byte:node.end_byte]
        )

    for child in node.children:
        show_ts_calls(child)

show_ts_calls(ts_tree.root_node)

from app.ingestion.call_extractor import extract_typescript_calls

ts_calls = extract_typescript_calls(
    ts_source,
    file_path="calculator.ts"
)

print("\nTypeScript calls:")
pprint(ts_calls)