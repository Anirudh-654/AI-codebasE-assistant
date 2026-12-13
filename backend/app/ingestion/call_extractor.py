
from pathlib import Path

from app.ingestion.code_parser import parse_code


def extract_python_calls(
    source_code: str,
    file_path: str = None
) -> list[dict]:

    tree = parse_code(source_code, "python")
    source_bytes = source_code.encode("utf-8")

    calls = []

    def get_node_text(node):
        return source_bytes[
            node.start_byte:node.end_byte
        ].decode("utf-8")

    def traverse(
        node,
        current_function=None,
        current_class=None
    ):

        # Track the current class
        if node.type == "class_definition":
            name_node = node.child_by_field_name("name")

            class_name = (
                get_node_text(name_node)
                if name_node else None
            )

            for child in node.children:
                traverse(
                    child,
                    current_function,
                    class_name
                )

            return

        # Track the current function or method
        if node.type == "function_definition":
            name_node = node.child_by_field_name("name")

            function_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            qualified_name = (
                f"{current_class}.{function_name}"
                if current_class
                else function_name
            )

            for child in node.children:
                traverse(
                    child,
                    qualified_name,
                    current_class
                )

            return

        # Identify function calls
        if node.type == "call":
            function_node = node.child_by_field_name(
                "function"
            )

            if function_node:
                called_expression = get_node_text(
                    function_node
                )

                called_name = called_expression.split(".")[-1]

                calls.append({
                    "file_path": file_path,
                    "caller": current_function or "<module>",
                    "called_name": called_name,
                    "called_expression": called_expression,
                    "line": node.start_point.row + 1,
                    "start_byte": node.start_byte,
                    "end_byte": node.end_byte
                })

        # Continue traversing
        for child in node.children:
            traverse(
                child,
                current_function,
                current_class
            )

    traverse(tree.root_node)

    return calls


def extract_javascript_calls(
    source_code: str,
    file_path: str = None
) -> list[dict]:

    tree = parse_code(source_code, "javascript")
    source_bytes = source_code.encode("utf-8")

    calls = []

    def get_node_text(node):
        return source_bytes[
            node.start_byte:node.end_byte
        ].decode("utf-8")

    def traverse(
        node,
        current_function=None,
        current_class=None
    ):

        # Detect class declarations
        if node.type == "class_declaration":
            name_node = node.child_by_field_name("name")

            class_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            for child in node.children:
                traverse(
                    child,
                    current_function,
                    class_name
                )

            return

        # Detect class methods
        if node.type == "method_definition":
            name_node = node.child_by_field_name("name")

            method_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            qualified_name = (
                f"{current_class}.{method_name}"
                if current_class
                else method_name
            )

            for child in node.children:
                traverse(
                    child,
                    qualified_name,
                    current_class
                )

            return

        # Detect regular functions
        if node.type == "function_declaration":
            name_node = node.child_by_field_name("name")

            function_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            for child in node.children:
                traverse(
                    child,
                    function_name,
                    current_class
                )

            return

        # Detect arrow functions
        if node.type == "variable_declarator":
            value_node = node.child_by_field_name("value")
            name_node = node.child_by_field_name("name")

            if (
                value_node
                and value_node.type == "arrow_function"
            ):
                function_name = (
                    get_node_text(name_node)
                    if name_node else "anonymous"
                )

                for child in value_node.children:
                    traverse(
                        child,
                        function_name,
                        current_class
                    )

                return

        # Detect function calls
        if node.type == "call_expression":
            function_node = node.child_by_field_name(
                "function"
            )

            if function_node:
                called_expression = get_node_text(
                    function_node
                )

                calls.append({
                    "file_path": file_path,
                    "caller": current_function or "<module>",
                    "called_name": called_expression.split(".")[-1],
                    "called_expression": called_expression,
                    "line": node.start_point.row + 1,
                    "start_byte": node.start_byte,
                    "end_byte": node.end_byte
                })

        for child in node.children:
            traverse(
                child,
                current_function,
                current_class
            )

    traverse(tree.root_node)

    return calls


def extract_typescript_calls(
    source_code: str,
    file_path: str = None,
    language: str = "typescript"
) -> list[dict]:

    tree = parse_code(source_code, language)
    source_bytes = source_code.encode("utf-8")

    calls = []

    def get_node_text(node):
        return source_bytes[
            node.start_byte:node.end_byte
        ].decode("utf-8")

    def traverse(
        node,
        current_function=None,
        current_class=None
    ):

        # Class declarations
        if node.type == "class_declaration":
            name_node = node.child_by_field_name("name")

            class_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            for child in node.children:
                traverse(
                    child,
                    current_function,
                    class_name
                )

            return

        # Class methods
        if node.type == "method_definition":
            name_node = node.child_by_field_name("name")

            method_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            qualified_name = (
                f"{current_class}.{method_name}"
                if current_class
                else method_name
            )

            for child in node.children:
                traverse(
                    child,
                    qualified_name,
                    current_class
                )

            return

        # Regular functions
        if node.type == "function_declaration":
            name_node = node.child_by_field_name("name")

            function_name = (
                get_node_text(name_node)
                if name_node else "anonymous"
            )

            for child in node.children:
                traverse(
                    child,
                    function_name,
                    current_class
                )

            return

        # Arrow functions
        if node.type == "variable_declarator":
            value_node = node.child_by_field_name("value")
            name_node = node.child_by_field_name("name")

            if (
                value_node
                and value_node.type == "arrow_function"
            ):
                function_name = (
                    get_node_text(name_node)
                    if name_node else "anonymous"
                )

                for child in value_node.children:
                    traverse(
                        child,
                        function_name,
                        current_class
                    )

                return

        # Function calls
        if node.type == "call_expression":
            function_node = node.child_by_field_name(
                "function"
            )

            if function_node:
                called_expression = get_node_text(
                    function_node
                )

                calls.append({
                    "file_path": file_path,
                    "caller": current_function or "<module>",
                    "called_name": called_expression.split(".")[-1],
                    "called_expression": called_expression,
                    "line": node.start_point.row + 1,
                    "start_byte": node.start_byte,
                    "end_byte": node.end_byte
                })

        for child in node.children:
            traverse(
                child,
                current_function,
                current_class
            )

    traverse(tree.root_node)

    return calls


def extract_document_calls(
    documents: list[dict]
) -> list[dict]:
    """
    Extract function calls from multiple repository documents.
    Automatically selects the appropriate extractor.
    """

    all_calls = []

    for document in documents:
        file_path = document["file_path"]
        source_code = document["content"]

        extension = Path(file_path).suffix.lower()

        if extension == ".py":
            calls = extract_python_calls(
                source_code,
                file_path
            )

        elif extension in (".js", ".jsx"):
            calls = extract_javascript_calls(
                source_code,
                file_path
            )

        elif extension == ".ts":
            calls = extract_typescript_calls(
                source_code,
                file_path,
                language="typescript"
            )

        elif extension == ".tsx":
            calls = extract_typescript_calls(
                source_code,
                file_path,
                language="tsx"
            )

        else:
            continue

        all_calls.extend(calls)

    return all_calls
