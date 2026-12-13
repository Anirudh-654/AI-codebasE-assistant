from app.graph.unified_graph import build_unified_graph
from app.graph.unified_traversal import (
    get_chunk_graph_distances,
    get_related_chunks_from_function,
)
from app.vector_store import hybrid_search
from app.graph import graph_retrieval


def test_unified_graph_supports_reverse_traversal() -> None:
    graph = build_unified_graph(
        dependency_graph={
            "edges": [{
                "source_file": "app.py",
                "target_file": "core.py",
            }],
        },
        function_call_graph={
            "edges": [{
                "source_chunk_id": "chunk_1",
                "target_chunk_id": "chunk_2",
            }],
        },
        chunks=[
            {"chunk_id": "chunk_1", "file_path": "app.py"},
            {"chunk_id": "chunk_2", "file_path": "core.py"},
        ],
    )

    assert graph["reverse_file_adjacency"]["core.py"] == ["app.py"]
    assert graph["reverse_function_adjacency"]["chunk_2"] == ["chunk_1"]
    assert get_related_chunks_from_function(
        "chunk_2",
        graph,
        function_depth=1,
        file_depth=0,
        direction="reverse",
    ) == ["chunk_2", "chunk_1"]
    assert "chunk_1" in get_chunk_graph_distances(
        "chunk_2",
        graph,
        function_depth=1,
        file_depth=0,
        direction="reverse",
    )


def test_adaptive_hybrid_search_uses_multiple_queries(monkeypatch) -> None:
    calls = []

    def fake_search_code(*, query, **_kwargs):
        calls.append(query)
        return [{
            "chunk_id": f"chunk-{len(calls)}",
            "file_path": "app.py",
            "name": "run",
            "type": "function",
            "code": "def run(): pass",
            "language": "python",
        }]

    class FakeBM25:
        def search(self, *, query, **_kwargs):
            calls.append(query)
            return []

    monkeypatch.setattr(hybrid_search, "search_code", fake_search_code)
    monkeypatch.setattr(
        hybrid_search,
        "get_cached_bm25_searcher",
        lambda *_args: FakeBM25(),
    )

    results = hybrid_search.hybrid_search(
        query="How does authentication work?",
        chunks=[],
        limit=5,
        repository_id="repo",
        query_mode="adaptive",
    )

    assert len(calls) > 2
    assert "How does authentication work?" in calls
    assert results


def test_graph_similarity_threshold_filters_low_relevance(monkeypatch) -> None:
    monkeypatch.setattr(
        graph_retrieval,
        "rerank_results",
        lambda **_kwargs: [
            {"chunk_id": "low", "reranker_score": -2.0},
            {"chunk_id": "high", "reranker_score": 2.0},
        ],
    )

    results = graph_retrieval.rank_graph_chunks_by_relevance(
        query="auth",
        graph_results=[
            {"chunk_id": "low"},
            {"chunk_id": "high"},
        ],
        original_results=[],
        limit=5,
        similarity_threshold=0.7,
    )

    assert [result["chunk_id"] for result in results] == ["high"]
