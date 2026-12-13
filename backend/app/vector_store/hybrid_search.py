
from collections import deque


from app.vector_store.semantic_search import search_code
from app.vector_store.bm25_search import (
    BM25CodeSearch,
    get_cached_bm25_searcher,
)
from app.embeddings.reranker import rerank_results
from app.vector_store.query_rewriter import rewrite_query
from app.vector_store.multi_query import generate_multiple_queries

from app.graph.unified_graph import build_unified_graph

from app.graph.unified_traversal import (
    get_related_chunks_from_function,
    get_chunk_graph_distances
)



from app.retrieval.parent_child import (
    build_parent_lookup,
    expand_with_parent_context
)

from app.graph.graph_retrieval import (
    graph_retrieve,
    rank_graph_chunks_by_relevance
)

from app.graph.graph_traversal import build_bidirectional_graph


# ============================================================
# 1. RECIPROCAL RANK FUSION
# ============================================================

def reciprocal_rank_fusion(
    result_lists: list[list[dict]],
    k: int = 60,
    limit: int = 5
) -> list[dict]:

    fused_scores = {}
    chunk_data = {}

    for results in result_lists:
        for rank, result in enumerate(results, start=1):

            chunk_id = result["chunk_id"]

            score = 1 / (k + rank)

            fused_scores[chunk_id] = (
                fused_scores.get(chunk_id, 0) + score
            )

            chunk_data[chunk_id] = result

    ranked_ids = sorted(
        fused_scores,
        key=lambda chunk_id: fused_scores[chunk_id],
        reverse=True
    )

    final_results = []

    for chunk_id in ranked_ids[:limit]:

        result = chunk_data[chunk_id].copy()

        result["rrf_score"] = fused_scores[chunk_id]

        final_results.append(result)

    return final_results


# ============================================================
# 2. PARENT-CHILD RETRIEVAL
# ============================================================

def expand_results_with_parents(
    results: list[dict],
    chunks: list[dict]
) -> list[dict]:

    parent_lookup = build_parent_lookup(chunks)

    return expand_with_parent_context(
        results,
        parent_lookup
    )


# ============================================================
# 3. FILE-LEVEL GRAPH DISTANCE CALCULATION
# ============================================================

def normalize_graph_path(file_path: str) -> str:

    return file_path.replace("\\", "/").strip("/")


def calculate_file_graph_distances(
    results: list[dict],
    chunks: list[dict],
    dependency_graph: dict,
    max_depth: int = 2
) -> dict:

    # --------------------------------------------------------
    # 1. Build bidirectional file adjacency
    # --------------------------------------------------------

    adjacency = {}

    for edge in dependency_graph.get("edges", []):

        source = normalize_graph_path(
            edge["source_file"]
        )

        target = normalize_graph_path(
            edge["target_file"]
        )

        adjacency.setdefault(source, set()).add(target)
        adjacency.setdefault(target, set()).add(source)

    graph_files = set(adjacency.keys())

    # --------------------------------------------------------
    # 2. Match repository chunk paths to graph file paths
    # --------------------------------------------------------

    def find_graph_file(file_path: str):

        normalized = normalize_graph_path(file_path)

        matches = [
            graph_file
            for graph_file in graph_files
            if (
                normalized == graph_file
                or normalized.endswith("/" + graph_file)
                or graph_file.endswith("/" + normalized)
            )
        ]

        if not matches:
            return None

        # Prefer the longest matching path.
        return max(matches, key=len)

    # --------------------------------------------------------
    # 3. Map files to their chunks
    # --------------------------------------------------------

    file_to_chunks = {}

    for chunk in chunks:

        graph_file = find_graph_file(
            chunk["file_path"]
        )

        if graph_file is not None:

            file_to_chunks.setdefault(
                graph_file, []
            ).append(chunk["chunk_id"])

    # --------------------------------------------------------
    # 4. BFS from every original retrieved result
    # --------------------------------------------------------

    chunk_distances = {}

    for result in results:

        start_file = find_graph_file(
            result["file_path"]
        )

        if start_file is None:
            continue

        distances = {
            start_file: 0
        }

        queue = deque([start_file])

        while queue:

            current = queue.popleft()

            current_distance = distances[current]

            if current_distance >= max_depth:
                continue

            for neighbor in adjacency.get(current, []):

                if neighbor in distances:
                    continue

                distances[neighbor] = current_distance + 1

                queue.append(neighbor)

        # ----------------------------------------------------
        # 5. Convert file distances into chunk distances
        # ----------------------------------------------------

        for file_path, distance in distances.items():

            for chunk_id in file_to_chunks.get(file_path, []):

                chunk_distances[chunk_id] = min(
                    distance,
                    chunk_distances.get(
                        chunk_id,
                        float("inf")
                    )
                )

    return chunk_distances


# ============================================================
# 4. RELEVANCE-AWARE GRAPH RETRIEVAL
# ============================================================


def expand_results_with_graph(
    query: str,
    results: list[dict],
    chunks: list[dict],
    dependency_graph: dict,
    function_call_graph: dict = None,
    max_depth: int = 1,
    similarity_threshold: float = 0.40,
    graph_limit: int = 5,
    limit: int = 5
) -> list[dict]:

    if not results or not dependency_graph:
        return results[:limit]

    # --------------------------------------------------------
    # 1. Discover graph-related chunks
    # --------------------------------------------------------

    graph_distance_lookup = {}

    if function_call_graph is not None:

        unified_graph = build_unified_graph(
            dependency_graph=dependency_graph,
            function_call_graph=function_call_graph,
            chunks=chunks
        )

        # Calculate graph distances.
        for result in results:

            distances = get_chunk_graph_distances(
                start_chunk_id=result["chunk_id"],
                unified_graph=unified_graph,
                function_depth=max_depth,
                file_depth=max_depth
            )

            for chunk_id, distance in distances.items():

                graph_distance_lookup[chunk_id] = min(
                    distance,
                    graph_distance_lookup.get(
                        chunk_id,
                        float("inf")
                    )
                )

        chunk_lookup = {
            chunk["chunk_id"]: chunk
            for chunk in chunks
        }

        graph_results = []
        seen_ids = set()

        for result in results:

            related_ids = get_related_chunks_from_function(
                start_chunk_id=result["chunk_id"],
                unified_graph=unified_graph,
                function_depth=max_depth,
                file_depth=max_depth
            )

            for chunk_id in related_ids:

                if chunk_id in seen_ids:
                    continue

                chunk = chunk_lookup.get(chunk_id)

                if chunk is None:
                    continue

                graph_results.append(chunk)
                seen_ids.add(chunk_id)

    else:

        # File-level GraphRAG.
        graph = build_bidirectional_graph(
            dependency_graph
        )

        graph_results = graph_retrieve(
            retrieved_chunks=results,
            all_chunks=chunks,
            graph=graph,
            max_depth=max_depth
        )

        graph_distance_lookup = calculate_file_graph_distances(
            results=results,
            chunks=chunks,
            dependency_graph=dependency_graph,
            max_depth=max_depth
        )

    # Original retrieval results are always distance zero.
    for result in results:
        graph_distance_lookup[result["chunk_id"]] = 0

    # --------------------------------------------------------
    # 2. Cross-Encoder ranks additional graph candidates
    # --------------------------------------------------------

    ranked_graph_results = rank_graph_chunks_by_relevance(
        query=query,
        graph_results=graph_results,
        original_results=results,
        limit=graph_limit,
        similarity_threshold=similarity_threshold
    )

    # --------------------------------------------------------
    # 3. Combine original and graph candidates
    # --------------------------------------------------------

    candidates = []
    seen_ids = set()

    for result in results + ranked_graph_results:

        chunk_id = result["chunk_id"]

        if chunk_id in seen_ids:
            continue

        candidate = result.copy()

        candidate["graph_distance"] = graph_distance_lookup.get(
            chunk_id
        )

        candidates.append(candidate)
        seen_ids.add(chunk_id)

    if not candidates:
        return []

    # --------------------------------------------------------
    # 4. Final Cross-Encoder ranking
    # --------------------------------------------------------

    final_results = rerank_results(
        query=query,
        results=candidates,
        limit=limit
    )

    # --------------------------------------------------------
    # 5. Return final ranked results
    # --------------------------------------------------------

    return final_results


# ============================================================
# 5. HYBRID SEARCH
# ============================================================

def hybrid_search(
    query: str,
    chunks: list[dict],
    limit: int = 5,
    language: str = None,
    chunk_type: str = None,
    file_path: str = None,
    directory_path: str = None,
    rerank: bool = False,
    include_parent_context: bool = False,
    include_graph_context: bool = False,
    dependency_graph: dict = None,
    function_call_graph: dict = None,
    graph_depth: int = 1,
    graph_similarity_threshold: float = 0.40,
    graph_limit: int = 5,
    repository_id: str = None,
    query_mode: str = "hybrid",
) -> list[dict]:

    if query_mode not in {"hybrid", "rewritten", "multi", "adaptive"}:
        raise ValueError(f"Unsupported query mode: {query_mode}")

    if query_mode == "hybrid":
        queries = [query]
    elif query_mode == "rewritten":
        queries = rewrite_query(query)
    elif query_mode == "multi":
        queries = generate_multiple_queries(query)
    else:
        queries = list(dict.fromkeys([
            query,
            *rewrite_query(query),
            *generate_multiple_queries(query),
        ]))[:6]

    bm25_engine = get_cached_bm25_searcher(repository_id, chunks)
    result_lists = []
    for search_query in queries:
        result_lists.append(search_code(
            query=search_query,
            limit=limit * 2,
            repository_id=repository_id,
            language=language,
            chunk_type=chunk_type,
            file_path=file_path,
            directory_path=directory_path,
        ))
        result_lists.append(bm25_engine.search(
            query=search_query,
            limit=limit * 2,
            language=language,
            chunk_type=chunk_type,
            file_path=file_path,
            directory_path=directory_path,
        ))

    fused_results = reciprocal_rank_fusion(result_lists, limit=limit * 2)

    # 4. Cross-Encoder reranking.
    if rerank and fused_results:

        final_results = rerank_results(
            query=query,
            results=fused_results,
            limit=limit
        )

    else:

        final_results = fused_results[:limit]

    # 5. Expand results using GraphRAG.
    if include_graph_context:

        if dependency_graph is None:

            raise ValueError(
                "dependency_graph must be provided "
                "when include_graph_context=True"
            )

        final_results = expand_results_with_graph(
            query=query,
            results=final_results,
            chunks=chunks,
            dependency_graph=dependency_graph,
            function_call_graph=function_call_graph,
            max_depth=graph_depth,
            similarity_threshold=graph_similarity_threshold,
            graph_limit=graph_limit,
            limit=limit
        )

    # 6. Parent context expansion.
    if include_parent_context:

        final_results = expand_results_with_parents(
            final_results,
            chunks
        )

    return final_results


# ============================================================
# 6. REWRITTEN HYBRID SEARCH
# ============================================================

def rewritten_hybrid_search(
    query: str,
    chunks: list[dict],
    limit: int = 5,
    language: str = None,
    chunk_type: str = None,
    file_path: str = None,
    directory_path: str = None,
    include_parent_context: bool = False
) -> list[dict]:

    # 1. Generate alternative queries.
    rewritten_queries = rewrite_query(query)

    print("\nGenerated queries:")

    for rewritten_query in rewritten_queries:
        print("-", rewritten_query)

    # 2. Build BM25 index once.
    bm25_engine = BM25CodeSearch(chunks)

    all_result_lists = []

    # 3. Search using every rewritten query.
    for rewritten_query in rewritten_queries:

        semantic_results = search_code(
            query=rewritten_query,
            limit=limit * 2,
            language=language,
            chunk_type=chunk_type,
            file_path=file_path,
            directory_path=directory_path
        )

        bm25_results = bm25_engine.search(
            query=rewritten_query,
            limit=limit * 2,
            language=language,
            chunk_type=chunk_type,
            file_path=file_path,
            directory_path=directory_path
        )

        all_result_lists.append(semantic_results)

        all_result_lists.append(bm25_results)

    # 4. Combine rankings using RRF.
    final_results = reciprocal_rank_fusion(
        all_result_lists,
        limit=limit
    )

    # 5. Expand parent context.
    if include_parent_context:

        final_results = expand_results_with_parents(
            final_results,
            chunks
        )

    return final_results


# ============================================================
# 7. MULTI-QUERY HYBRID SEARCH
# ============================================================

def multi_query_hybrid_search(
    query: str,
    chunks: list[dict],
    limit: int = 5,
    language: str = None,
    chunk_type: str = None,
    file_path: str = None,
    directory_path: str = None,
    include_parent_context: bool = False
) -> list[dict]:

    # 1. Generate multiple search queries.
    queries = generate_multiple_queries(query)

    print("\nGenerated search queries:")

    for generated_query in queries:
        print("-", generated_query)

    # 2. Build BM25 index once.
    bm25_searcher = BM25CodeSearch(chunks)

    all_result_lists = []

    # 3. Search using every generated query.
    for generated_query in queries:

        semantic_results = search_code(
            query=generated_query,
            limit=limit * 2,
            language=language,
            chunk_type=chunk_type,
            file_path=file_path,
            directory_path=directory_path
        )

        bm25_results = bm25_searcher.search(
            query=generated_query,
            limit=limit * 2,
            language=language,
            chunk_type=chunk_type,
            file_path=file_path,
            directory_path=directory_path
        )

        all_result_lists.append(semantic_results)

        all_result_lists.append(bm25_results)

    # 4. Merge rankings using RRF.
    final_results = reciprocal_rank_fusion(
        all_result_lists,
        k=60,
        limit=limit
    )

    # 5. Expand parent context.
    if include_parent_context:

        final_results = expand_results_with_parents(
            final_results,
            chunks
        )

    return final_results
