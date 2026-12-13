
from app.ingestion.code_parser import parse_code
from pathlib import Path


def get_node_text(node):
    """Convert a Tree-sitter node into readable text."""
    if node is None:
        return None

    return node.text.decode("utf-8")


def extract_import_item(node):
    """Extract an imported name and its optional alias."""

    if node.type == "aliased_import":
        return {
            "symbol": get_node_text(node.child_by_field_name("name")),
            "alias": get_node_text(node.child_by_field_name("alias"))
        }

    return {
        "symbol": get_node_text(node),
        "alias": None
    }


def extract_python_imports(source_code: str, file_path: str = None) -> list[dict]:

    tree = parse_code(source_code, language="python")
    imports = []

    def traverse(node):

        if node.type == "import_statement":

            for child in node.named_children:

                item = extract_import_item(child)

                imports.append({
                    "file_path": file_path,
                    "import_type": "module",
                    "module": item["symbol"],
                    "symbol": None,
                    "alias": item["alias"]
                })

        elif node.type == "import_from_statement":

            module_node = node.child_by_field_name("module_name")
            module = get_node_text(module_node)

            for child in node.named_children:

                if child == module_node:
                    continue

                item = extract_import_item(child)

                imports.append({
                    "file_path": file_path,
                    "import_type": "from",
                    "module": module,
                    "symbol": item["symbol"],
                    "alias": item["alias"]
                })

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)

    return imports



def extract_javascript_imports(
    source_code: str,
    language: str = "javascript",
    file_path: str = None
) -> list[dict]:

    tree = parse_code(source_code, language=language)
    imports = []

    def get_text(node):
        return node.text.decode("utf-8") if node else None

    def traverse(node):

        if node.type == "import_statement":

            source_node = node.child_by_field_name("source")

            if source_node is None:
                return

            module = get_text(source_node)[1:-1]

            # Detect TypeScript: import type ...
            is_type_only = any(
                child.type == "type"
                for child in node.children
            )

            import_clause = next(
                (
                    child for child in node.named_children
                    if child.type == "import_clause"
                ),
                None
            )

            if import_clause is None:

                imports.append({
                    "file_path": file_path,
                    "import_type": "side_effect",
                    "module": module,
                    "symbol": None,
                    "alias": None,
                    "is_type_only": is_type_only
                })

            else:

                for child in import_clause.named_children:

                    if child.type == "identifier":

                        imports.append({
                            "file_path": file_path,
                            "import_type": "default",
                            "module": module,
                            "symbol": get_text(child),
                            "alias": None,
                            "is_type_only": is_type_only
                        })

                    elif child.type == "named_imports":

                        for specifier in child.named_children:

                            if specifier.type == "import_specifier":

                                name = specifier.child_by_field_name("name")
                                alias = specifier.child_by_field_name("alias")

                                imports.append({
                                    "file_path": file_path,
                                    "import_type": "named",
                                    "module": module,
                                    "symbol": get_text(name),
                                    "alias": get_text(alias),
                                    "is_type_only": is_type_only
                                })

                    elif child.type == "namespace_import":

                        identifiers = [
                            item for item in child.named_children
                            if item.type == "identifier"
                        ]

                        alias = get_text(identifiers[-1]) if identifiers else None

                        imports.append({
                            "file_path": file_path,
                            "import_type": "namespace",
                            "module": module,
                            "symbol": "*",
                            "alias": alias,
                            "is_type_only": is_type_only
                        })

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)

    return imports


def extract_document_imports(documents: list[dict]) -> list[dict]:

    all_imports = []

    for document in documents:

        file_path = document["file_path"]
        content = document["content"]

        extension = Path(file_path).suffix.lower()

        imports = []

        if extension == ".py":
            imports = extract_python_imports(
                content,
                file_path=file_path
            )

        elif extension in {".js", ".jsx"}:
            imports = extract_javascript_imports(
                content,
                language="javascript",
                file_path=file_path
            )

        elif extension == ".ts":
            imports = extract_javascript_imports(
                content,
                language="typescript",
                file_path=file_path
            )

        elif extension == ".tsx":
            imports = extract_javascript_imports(
                content,
                language="tsx",
                file_path=file_path
            )

        # Keep a consistent metadata structure.
        for item in imports:
            item.setdefault("is_type_only", False)

        all_imports.extend(imports)

    return all_imports
