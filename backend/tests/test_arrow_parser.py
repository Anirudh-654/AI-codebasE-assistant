
from app.ingestion.code_parser import parse_code

code = """
const add = (a, b) => {
    return a + b;
};

export function calculateTotal(a, b) {
    return a + b;
}

export const multiply = (a, b) => a * b;
"""

tree = parse_code(code, language="javascript")

print(tree.root_node)

