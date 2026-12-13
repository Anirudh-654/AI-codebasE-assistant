
from collections import deque
import math

from app.embeddings.reranker import rerank_results


# ============================================================
# 1. PATH NORMALIZATION
# ============================================================

def normalize_path(path: str) -> str:

    normalized = str(path).replace("\\", "/")

    while normalized.startswith("./"):
        normalized = normalized[2:]

    return normalized.strip("/")


def match_graph_file(chunk_path: str, graph_files: set):

    normalized_chunk = normalize_path(chunk_path)

    matches = []

    for graph_file in graph_files:

        normalized_graph = normalize_path(graph_file)

        if (
            normalized_chunk == normalized_graph
            or normalized_chunk.endswith("/" + normalized_graph)
            or normalized_graph.endswith("/" + normalized_chunk)
        ):
            matches.append(normalized_graph)

    if not matches:
        return None

    return max(matches, key=len)


# ============================================================
# 2. GRAPH RETRIEVAL
# ============================================================

def graph_retrieve(
    retrieved_chunks: list[dict],
    all_chunks: list[dict],
    graph: dict,
    max_depth: int = 2
) -> list[dict]:

    if not retrieved_chunks:
        return []

    adjacency = {}

    for source, neighbors in graph.items():

        normalized_source = normalize_path(source)

        adjacency.setdefault(normalized_source, set())

        for neighbor in neighbors:

            normalized_neighbor = normalize_path(neighbor)

            adjacency[normalized_source].add(
                normalized_neighbor
            )

            adjacency.setdefault(
                normalized_neighbor, set()
            )

    graph_files = set(adjacency.keys())

    # Map graph files to code chunks.
    file_to_chunks = {}

    for chunk in all_chunks:

        graph_file = match_graph_file(
            chunk["file_path"],
            graph_files
        )

        if graph_file is None:
            continue

        file_to_chunks.setdefault(
            graph_file, []
        ).append(chunk)

    queue = deque()

    visited_files = set()

    discovered_chunks = {}

    # Add original chunks and all chunks in their files.
    for result in retrieved_chunks:

        discovered_chunks[result["chunk_id"]] = result

        graph_file = match_graph_file(
            result["file_path"],
            graph_files
        )

        if graph_file is None:
            continue

        if graph_file in visited_files:
            continue

        visited_files.add(graph_file)

        for chunk in file_to_chunks.get(graph_file, []):

            discovered_chunks[
                chunk["chunk_id"]
            ] = chunk

        queue.append((graph_file, 0))

    # BFS across neighboring files.
    while queue:

        current_file, depth = queue.popleft()

        if depth >= max_depth:
            continue

        for neighbor in adjacency.get(current_file, set()):

            if neighbor in visited_files:
                continue

            visited_files.add(neighbor)

            queue.append((neighbor, depth + 1))

            for chunk in file_to_chunks.get(neighbor, []):

                discovered_chunks[
                    chunk["chunk_id"]
                ] = chunk

    return list(discovered_chunks.values())


# ============================================================
# 3. CROSS-ENCODER GRAPH RANKING
# ============================================================

def rank_graph_chunks_by_relevance(
    query: str,
    graph_results: list[dict],
    original_results: list[dict],
    limit: int = 5,
    similarity_threshold: float = 0.40
) -> list[dict]:

    original_ids = {
        result["chunk_id"]
        for result in original_results
    }

    candidates = [
        chunk
        for chunk in graph_results
        if chunk["chunk_id"] not in original_ids
    ]

    if not candidates:
        return []

    # Use Cross-Encoder to rank graph candidates.
    ranked_results = rerank_results(
        query=query,
        results=candidates,
        limit=len(candidates)
    )

    if similarity_threshold <= 0:
        return ranked_results[:limit]

    # CrossEncoder scores are logits. Convert them to probabilities before
    # applying the configured relevance threshold.
    filtered_results = []
    for result in ranked_results:
        score = result["reranker_score"]
        probability = 1 / (1 + math.exp(-max(-60, min(60, score))))
        if probability >= similarity_threshold:
            filtered_results.append(result)

    return filtered_results[:limit]
