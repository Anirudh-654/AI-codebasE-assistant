
from app.ingestion.code_parser import parse_code

source_code = """
import React from "react";
import { useState as useMyState, useEffect } from "react";
import * as Utils from "./utils";
"""

tree = parse_code(source_code, language="javascript")
source_bytes = source_code.encode("utf-8")


def inspect_imports(node, level=0):

    if node.type in {
        "import_clause",
        "import_specifier",
        "namespace_import"
    }:

        print("\n" + "  " * level + node.type)

        for index, child in enumerate(node.children):

            print(
                "  " * (level + 1),
                "Child:", child.type,
                "| Field:", node.field_name_for_child(index),
                "| Value:", source_bytes[
                    child.start_byte:child.end_byte
                ].decode()
            )

    for child in node.children:
        inspect_imports(child, level + 1)


inspect_imports(tree.root_node)
