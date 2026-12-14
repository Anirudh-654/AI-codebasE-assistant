
try:
    # Current releases expose this convenience API directly.
    from tree_sitter_language_pack import get_parser
except ImportError:  # pragma: no cover - compatibility with older package builds
    from tree_sitter_language_pack import Pack

    _language_pack = Pack.new()

    def get_parser(language: str):
        return _language_pack.parser(language)


def parse_code(source_code: str, language: str = "python"):
    parser = get_parser(language)

    source_bytes = source_code.encode("utf-8")

    return parser.parse(source_bytes)


def print_syntax_tree(source_code: str, language: str = "python") -> None:
    """Print the parsed syntax tree for debugging."""
    tree = parse_code(source_code, language)

    def traverse(node, depth: int = 0) -> None:
        print(f"{'  ' * depth}{node.type}")
        for child in node.children:
            traverse(child, depth + 1)

    traverse(tree.root_node)


def extract_functions(source_code: str, language: str = "python"):
    """
    Extract function definitions from source code.
    """

    tree = parse_code(source_code, language)

    source_bytes = source_code.encode("utf-8")

    functions = []

    def traverse(node):

        if node.type == "function_definition":

            function_code = source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")

            functions.append({
                "type": "function",
                "start_byte": node.start_byte,
                "end_byte": node.end_byte,
                "code": function_code
            })

        # Visit child nodes
        for child in node.children:
            traverse(child)

    traverse(tree.root_node)

    return functions


def extract_classes(source_code: str, language: str = "python"):
    """
    Extract class definitions from source code.
    """

    tree = parse_code(source_code, language)

    source_bytes = source_code.encode("utf-8")

    classes = []

    def traverse(node):

        if node.type == "class_definition":

            class_code = source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")

            classes.append({
                "type": "class",
                "start_byte": node.start_byte,
                "end_byte": node.end_byte,
                "code": class_code
            })

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)

    return classes


def extract_methods(source_code: str, language: str = "python"):
    """
    Extract methods defined directly inside classes.
    """

    tree = parse_code(source_code, language)

    source_bytes = source_code.encode("utf-8")

    methods = []

    def traverse(node, class_name=None):

        # Identify class definitions
        if node.type == "class_definition":

            # Find the class name
            name_node = node.child_by_field_name("name")

            current_class = (
                source_bytes[name_node.start_byte:name_node.end_byte]
                .decode("utf-8")
                if name_node else None
            )

            # Visit the class's children
            for child in node.children:
                traverse(child, current_class)

            return

        # Identify methods inside classes
        if node.type == "function_definition" and class_name:

            name_node = node.child_by_field_name("name")

            method_name = (
                source_bytes[name_node.start_byte:name_node.end_byte]
                .decode("utf-8")
                if name_node else None
            )

            method_code = source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")

            methods.append({
                "type": "method",
                "class_name": class_name,
                "method_name": method_name,
                "start_byte": node.start_byte,
                "end_byte": node.end_byte,
                "code": method_code
            })

        # Continue traversing nested nodes
        for child in node.children:
            traverse(child, class_name)

    traverse(tree.root_node)

    return methods



def extract_code_units(
    source_code: str,
    language: str = "python",
    file_path: str = None
):
    """
    Extract functions, classes, and methods with metadata.
    """

    tree = parse_code(source_code, language)
    source_bytes = source_code.encode("utf-8")

    chunks = []

    def get_name(node):
        name_node = node.child_by_field_name("name")

        if name_node:
            return source_bytes[
                name_node.start_byte:name_node.end_byte
            ].decode("utf-8")

        return "unknown"

    def add_chunk(node, chunk_type, name, parent_id=None):

        chunk_id = f"chunk_{len(chunks) + 1}"

        chunks.append({
            "chunk_id": chunk_id,
            "file_path": file_path,
            "language": language,
            "type": chunk_type,
            "name": name,
            "parent_id": parent_id,
            "start_byte": node.start_byte,
            "end_byte": node.end_byte,
            "start_line": node.start_point.row + 1,
            "end_line": node.end_point.row + 1,
            "code": source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")
        })

        return chunk_id

    def traverse(node, parent_class_id=None):

        if node.type == "class_definition":

            class_name = get_name(node)

            class_id = add_chunk(
                node,
                "class",
                class_name
            )

            for child in node.children:
                traverse(child, class_id)

        elif node.type == "function_definition":

            function_name = get_name(node)

            if parent_class_id:
                add_chunk(
                    node,
                    "method",
                    function_name,
                    parent_class_id
                )
            else:
                add_chunk(
                    node,
                    "function",
                    function_name
                )

        else:
            for child in node.children:
                traverse(child, parent_class_id)

    for child in tree.root_node.children:
        traverse(child)

    return chunks



def extract_javascript_code_units(
    source_code: str,
    language: str = "javascript",
    file_path: str = None
):
    """
    Extract JavaScript functions, arrow functions,
    classes, and methods.
    """

    tree = parse_code(source_code, language)
    source_bytes = source_code.encode("utf-8")

    chunks = []

    def get_name(node, field="name"):

        name_node = node.child_by_field_name(field)

        if name_node:
            return source_bytes[
                name_node.start_byte:name_node.end_byte
            ].decode("utf-8")

        return "anonymous"

    def add_chunk(node, chunk_type, name, parent_id=None):

        chunk_id = f"chunk_{len(chunks) + 1}"

        chunks.append({
            "chunk_id": chunk_id,
            "file_path": file_path,
            "language": language,
            "type": chunk_type,
            "name": name,
            "parent_id": parent_id,
            "start_byte": node.start_byte,
            "end_byte": node.end_byte,
            "start_line": node.start_point.row + 1,
            "end_line": node.end_point.row + 1,
            "code": source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")
        })

        return chunk_id

    def extract_class_methods(class_node, class_id):

        for child in class_node.children:

            if child.type == "class_body":

                for member in child.children:

                    if member.type == "method_definition":

                        method_name = get_name(member)

                        add_chunk(
                            member,
                            "method",
                            method_name,
                            class_id
                        )

    def process_declaration(node, original_node):

        # Regular function declaration
        if node.type == "function_declaration":

            function_name = get_name(node)

            add_chunk(
                original_node,
                "function",
                function_name
            )

        # Class declaration
        elif node.type == "class_declaration":

            class_name = get_name(node)

            class_id = add_chunk(
                original_node,
                "class",
                class_name
            )

            extract_class_methods(node, class_id)

        # Variable declaration containing arrow functions
        elif node.type == "lexical_declaration":

            declarators = [
                child for child in node.children
                if child.type == "variable_declarator"
            ]

            for declarator in declarators:

                value_node = declarator.child_by_field_name("value")

                if value_node and value_node.type == "arrow_function":

                    function_name = get_name(declarator)

                    # Preserve the complete declaration when it
                    # contains only one variable declarator.
                    code_node = (
                        original_node
                        if len(declarators) == 1
                        else declarator
                    )

                    add_chunk(
                        code_node,
                        "function",
                        function_name
                    )

    # Process top-level declarations
    for node in tree.root_node.children:

        if node.type == "export_statement":

            declaration = node.child_by_field_name("declaration")

            if declaration:
                process_declaration(declaration, node)

        else:
            process_declaration(node, node)

    return chunks


def extract_typescript_code_units(
    source_code: str,
    language: str = "typescript",
    file_path: str = None
):
    """
    Extract TypeScript functions, classes,
    methods, interfaces, and type aliases.
    """

    tree = parse_code(source_code, language)
    source_bytes = source_code.encode("utf-8")

    chunks = []

    def get_name(node):

        name_node = node.child_by_field_name("name")

        if name_node:
            return source_bytes[
                name_node.start_byte:name_node.end_byte
            ].decode("utf-8")

        return "anonymous"

    def add_chunk(node, chunk_type, name, parent_id=None):

        chunk_id = f"chunk_{len(chunks) + 1}"

        chunks.append({
            "chunk_id": chunk_id,
            "file_path": file_path,
            "language": language,
            "type": chunk_type,
            "name": name,
            "parent_id": parent_id,
            "start_byte": node.start_byte,
            "end_byte": node.end_byte,
            "start_line": node.start_point.row + 1,
            "end_line": node.end_point.row + 1,
            "code": source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")
        })

        return chunk_id

    def process_class(node):

        class_id = add_chunk(
            node,
            "class",
            get_name(node)
        )

        for child in node.children:

            if child.type == "class_body":

                for member in child.children:

                    if member.type == "method_definition":

                        add_chunk(
                            member,
                            "method",
                            get_name(member),
                            class_id
                        )

    # Inspect top-level declarations
    for node in tree.root_node.children:

        if node.type == "export_statement":

            declaration = node.child_by_field_name("declaration")

            if declaration:
                node_to_process = declaration
            else:
                continue

        else:
            node_to_process = node

        if node_to_process.type == "function_declaration":

            add_chunk(
                node,
                "function",
                get_name(node_to_process)
            )

        elif node_to_process.type == "class_declaration":

            process_class(node)

        elif node_to_process.type == "interface_declaration":

            add_chunk(
                node,
                "interface",
                get_name(node_to_process)
            )

        elif node_to_process.type == "type_alias_declaration":

            add_chunk(
                node,
                "type",
                get_name(node_to_process)
            )

    return chunks


def extract_tsx_code_units(
    source_code: str,
    language: str = "tsx",
    file_path: str = None
):
    """
    Extract TSX interfaces, types, functions,
    classes, methods, and React arrow components.
    """

    tree = parse_code(source_code, language)
    source_bytes = source_code.encode("utf-8")

    chunks = []

    def get_name(node):

        name_node = node.child_by_field_name("name")

        if name_node:
            return source_bytes[
                name_node.start_byte:name_node.end_byte
            ].decode("utf-8")

        return "anonymous"

    def add_chunk(node, chunk_type, name, parent_id=None):

        chunk_id = f"chunk_{len(chunks) + 1}"

        chunks.append({
            "chunk_id": chunk_id,
            "file_path": file_path,
            "language": language,
            "type": chunk_type,
            "name": name,
            "parent_id": parent_id,
            "start_byte": node.start_byte,
            "end_byte": node.end_byte,
            "start_line": node.start_point.row + 1,
            "end_line": node.end_point.row + 1,
            "code": source_bytes[
                node.start_byte:node.end_byte
            ].decode("utf-8")
        })

        return chunk_id

    def process_class(node):

        class_id = add_chunk(
            node,
            "class",
            get_name(node)
        )

        for child in node.children:

            if child.type == "class_body":

                for member in child.children:

                    if member.type == "method_definition":

                        add_chunk(
                            member,
                            "method",
                            get_name(member),
                            class_id
                        )

    for node in tree.root_node.children:

        if node.type == "export_statement":

            declaration = node.child_by_field_name("declaration")

            if declaration:
                node_to_process = declaration
            else:
                continue

        else:
            node_to_process = node

        if node_to_process.type == "interface_declaration":

            add_chunk(
                node,
                "interface",
                get_name(node_to_process)
            )

        elif node_to_process.type == "type_alias_declaration":

            add_chunk(
                node,
                "type",
                get_name(node_to_process)
            )

        elif node_to_process.type == "function_declaration":

            add_chunk(
                node,
                "function",
                get_name(node_to_process)
            )

        elif node_to_process.type == "class_declaration":

            process_class(node)

        elif node_to_process.type == "lexical_declaration":

            for child in node_to_process.children:

                if child.type != "variable_declarator":
                    continue

                value_node = child.child_by_field_name("value")

                if value_node and value_node.type == "arrow_function":

                    component_name = get_name(child)

                    add_chunk(
                        node,
                        "function",
                        component_name
                    )

    return chunks
