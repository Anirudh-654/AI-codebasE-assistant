
from app.ingestion.code_parser import parse_code

code = """
function add(a, b) {
    return a + b;
}

class Calculator {
    subtract(a, b) {
        return a - b;
    }
}
"""

tree = parse_code(code, language="javascript")

print(tree.root_node)
