from app.ingestion.code_parser import print_syntax_tree

code = """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""

print_syntax_tree(code)

from app.ingestion.code_parser import parse_code

code = """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""

tree = parse_code(code)

root = tree.root_node

for node in root.children:
    print("Node type:", node.type)
    print("Start byte:", node.start_byte)
    print("End byte:", node.end_byte)

    extracted = code.encode("utf-8")[
        node.start_byte:node.end_byte
    ]

    print("Extracted code:")
    print(extracted.decode("utf-8"))
    print("--------------------")