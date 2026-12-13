
from app.ingestion.code_parser import parse_code

code = """
interface User {
    name: string;
    age: number;
}

function getUser(): User {
    return {
        name: "Anirudh",
        age: 24
    };
}
"""

tree = parse_code(code, language="typescript")

print(tree.root_node)
