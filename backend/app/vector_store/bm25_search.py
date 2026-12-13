
import re
from threading import Lock
from rank_bm25 import BM25Plus # type: ignore
from pathlib import PurePosixPath

# Synonyms for common programming operations.
SYNONYMS = {
    "addition": ["add", "sum", "plus"],
    "subtraction": ["subtract", "minus", "difference"],
    "multiplication": ["multiply", "product"],
    "division": ["divide", "quotient"],
    "maximum": ["max", "largest"],
    "minimum": ["min", "smallest"],
    "searching": ["search", "find"],
    "sorting": ["sort", "order"]
}


def tokenize_code(text: str) -> list[str]:
    """
    Tokenize code while preserving useful identifiers.
    Splits camelCase and snake_case identifiers.
    """

    # Split camelCase: calculateTotal -> calculate Total
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)

    # Split snake_case and other separators.
    text = re.sub(r"[_\-/.:]", " ", text)

    # Convert to lowercase and extract tokens.
    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())

    return tokens


def expand_query(query: str) -> list[str]:
    """
    Expand natural-language queries using programming synonyms.
    """

    tokens = tokenize_code(query)
    expanded_tokens = tokens.copy()

    for token in tokens:
        if token in SYNONYMS:
            expanded_tokens.extend(SYNONYMS[token])

    return expanded_tokens


class BM25CodeSearch:

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks

        documents = []

        for chunk in chunks:

            # Boost function/class names by repeating them.
            searchable_text = (
                f"{chunk.get('name', '')} "
                f"{chunk.get('name', '')} "
                f"{chunk.get('name', '')} "
                f"{chunk.get('type', '')} "
                f"{chunk.get('file_path', '')} "
                f"{chunk.get('code', '')}"
            )

            documents.append(tokenize_code(searchable_text))

        self.bm25 = BM25Plus(documents) if documents else None

    
    
    def search(
        self,
        query: str,
        limit: int = 5,
        language: str = None,
        chunk_type: str = None,
        file_path: str = None,
        directory_path: str = None
    ) -> list[dict]:

        if not self.chunks or self.bm25 is None:
            return []

        if limit <= 0:
            return []

        # Expand the query before BM25 scoring.
        query_tokens = expand_query(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )

        results = []

        # Normalize directory path for cross-platform comparison.
        target_directory = None

        if directory_path:
            target_directory = PurePosixPath(
                directory_path.replace("\\", "/")
            )

        for index in ranked_indices:

            chunk = self.chunks[index]

            # Language filter
            if language and chunk["language"] != language:
                continue

            # Chunk type filter
            if chunk_type and chunk["type"] != chunk_type:
                continue

            # Exact file-path filter
            if file_path:
                if chunk["file_path"] != file_path:
                    continue

            # Directory-path filter
            if target_directory:
                chunk_path = PurePosixPath(
                    chunk["file_path"].replace("\\", "/")
                )

                try:
                    chunk_path.relative_to(target_directory)
                except ValueError:
                    continue

            # Ignore zero or negative BM25 scores.
            if scores[index] <= 0:
                continue

            result = chunk.copy()
            result["bm25_score"] = float(scores[index])

            results.append(result)

            if len(results) >= limit:
                break

        return results


_BM25_CACHE: dict[str, tuple[tuple, BM25CodeSearch]] = {}
_BM25_CACHE_LOCK = Lock()


def get_cached_bm25_searcher(
    repository_id: str | None,
    chunks: list[dict],
) -> BM25CodeSearch:
    """Reuse a repository BM25 index without retaining stale repository data."""
    if not repository_id:
        return BM25CodeSearch(chunks)

    signature = tuple(
        (
            chunk.get("chunk_id"),
            chunk.get("file_path"),
            len(chunk.get("code", "")),
        )
        for chunk in chunks
    )
    with _BM25_CACHE_LOCK:
        cached = _BM25_CACHE.get(repository_id)
        if cached and cached[0] == signature:
            return cached[1]
        searcher = BM25CodeSearch(chunks)
        _BM25_CACHE[repository_id] = (signature, searcher)
        return searcher


def clear_bm25_cache(repository_id: str) -> None:
    with _BM25_CACHE_LOCK:
        _BM25_CACHE.pop(repository_id, None)


