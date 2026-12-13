
from pathlib import Path


JS_EXTENSIONS = [
    ".js",
    ".jsx",
    ".ts",
    ".tsx"
]


def get_source_path(source_file: str, root: Path) -> Path | None:

    source = Path(source_file)

    if source.is_absolute():
        resolved = source.resolve()
    else:
        current_path = source.resolve()

        if current_path.is_file():
            resolved = current_path
        else:
            resolved = (root / source).resolve()

    # Ensure the source belongs to this repository.
    try:
        resolved.relative_to(root)
    except ValueError:
        return None

    return resolved


def resolve_javascript_import(
    source_file: str,
    import_path: str,
    repo_root: str
) -> str | None:

    # Ignore external packages.
    if not import_path.startswith("."):
        return None

    root = Path(repo_root).resolve()
    source = get_source_path(source_file, root)

    if source is None:
        return None

    source_directory = source.parent
    target = (source_directory / import_path).resolve()

    try:
        target.relative_to(root)
    except ValueError:
        return None

    candidates = []

    if target.is_file():
        candidates.append(target)

    for extension in JS_EXTENSIONS:
        candidate = target.with_suffix(extension)

        if candidate.is_file():
            candidates.append(candidate)

    for extension in JS_EXTENSIONS:
        candidate = target / f"index{extension}"

        if candidate.is_file():
            candidates.append(candidate)

    if not candidates:
        return None

    return candidates[0].relative_to(root).as_posix()




def resolve_python_import(
    source_file: str,
    import_path: str,
    repo_root: str,
    symbol: str = None
) -> str | None:
    root = Path(repo_root).resolve()
    source = get_source_path(source_file, root)

    if source is None:
        return None

    import_path = import_path.strip()

    if not import_path:
        return None

    # Helper: check candidate files and return a repository-relative path.
    def find_existing_file(candidates):
        for candidate in candidates:
            candidate = candidate.resolve()

            try:
                candidate.relative_to(root)
            except ValueError:
                continue

            if candidate.is_file():
                return candidate.relative_to(root).as_posix()

        return None

    # -----------------------------------------
    # 1. Handle relative imports
    # -----------------------------------------
    if import_path.startswith("."):
        level = len(import_path) - len(import_path.lstrip("."))
        module_name = import_path[level:]

        package_parts = list(source.parent.relative_to(root).parts)

        remove_count = level - 1

        if remove_count > len(package_parts):
            return None

        if remove_count:
            package_parts = package_parts[:-remove_count]

        base_directory = root.joinpath(*package_parts)

        if module_name:
            module_path = base_directory.joinpath(*module_name.split("."))

            candidates = [
                module_path.with_suffix(".py"),
                module_path / "__init__.py"
            ]

        elif symbol:
            symbol_path = base_directory.joinpath(*symbol.split("."))

            candidates = [
                symbol_path.with_suffix(".py"),
                symbol_path / "__init__.py",
                base_directory / "__init__.py"
            ]

        else:
            candidates = [
                base_directory / "__init__.py"
            ]

        return find_existing_file(candidates)

    # -----------------------------------------
    # 2. Handle absolute imports
    # -----------------------------------------
    module_path = Path(*import_path.split("."))

    # Search from the importing file's directory
    # and progressively move toward the repository root.
    search_roots = []
    current = source.parent

    while True:
        search_roots.append(current)

        if current == root:
            break

        if root not in current.parents:
            break

        current = current.parent

    # Also support common Python source layouts.
    search_roots.append(root / "src")

    candidates = []

    for search_root in search_roots:
        module_file = search_root / module_path

        candidates.extend([
            module_file.with_suffix(".py"),
            module_file / "__init__.py"
        ])

    return find_existing_file(candidates)


def build_dependency_graph(
    imports: list[dict],
    repo_root: str
) -> dict:

    root = Path(repo_root).resolve()

    edges = []
    unresolved = []

    for item in imports:

        source_file = item["file_path"]
        module = item["module"]

        extension = Path(source_file).suffix.lower()

        # Resolve Python imports.
        if extension == ".py":

            target_file = resolve_python_import(
                source_file=source_file,
                import_path=module,
                repo_root=repo_root,
                symbol=item.get("symbol")
            )

        # Resolve JavaScript and TypeScript imports.
        elif extension in {".js", ".jsx", ".ts", ".tsx"}:

            target_file = resolve_javascript_import(
                source_file=source_file,
                import_path=module,
                repo_root=repo_root
            )

        else:
            target_file = None

        # Normalize source path.
        source_path = get_source_path(source_file, root)

        if source_path is None:
            continue

        normalized_source = source_path.relative_to(
            root
        ).as_posix()

        if target_file:

            target_path = Path(target_file)

            if not target_path.is_absolute():
                target_path = (root / target_path).resolve()
            else:
                target_path = target_path.resolve()

            try:
                normalized_target = target_path.relative_to(
                    root
                ).as_posix()

            except ValueError:

                unresolved.append({
                    "source_file": normalized_source,
                    "module": module,
                    "symbol": item.get("symbol")
                })

                continue

            edges.append({
                "source_file": normalized_source,
                "target_file": normalized_target,
                "module": module,
                "symbol": item.get("symbol"),
                "import_type": item["import_type"],
                "is_type_only": item.get("is_type_only", False)
            })

        else:

            unresolved.append({
                "source_file": normalized_source,
                "module": module,
                "symbol": item.get("symbol")
            })

    return {
        "edges": edges,
        "unresolved": unresolved,
        "total_edges": len(edges),
        "total_unresolved": len(unresolved)
    }
