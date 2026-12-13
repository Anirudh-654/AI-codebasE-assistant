
from app.ingestion.code_parser import parse_code

source_code = """
import os
import pandas as pd
from pathlib import Path
from app.ingestion.chunking import chunk_documents
"""

tree = parse_code(source_code, language="python")


def inspect_import_nodes(node):

    if node.type in {"import_statement", "import_from_statement"}:

        print("\nImport:", node.text.decode("utf-8"))
        print("Node type:", node.type)

        for index, child in enumerate(node.children):
            field_name = node.field_name_for_child(index)

            print(
                "  Child:",
                child.type,
                "| Field:",
                field_name,
                "| Value:",
                child.text.decode("utf-8")
            )

    for child in node.children:
        inspect_import_nodes(child)


inspect_import_nodes(tree.root_node)
