from app.rag.generator import generate_answer
from app.services.repository_service import append_chat_history, get_repository
from app.vector_store.bm25_search import get_cached_bm25_searcher
from app.vector_store.hybrid_search import hybrid_search


def answer_question(repository_id: str, question: str, use_graph_context: bool = True) -> dict:
    record = get_repository(repository_id)
    if record.get("status") != "ready":
        raise ValueError("The repository has not finished indexing.")

    data = record["data"]
    chunks = data["chunks"]
    try:
        results = hybrid_search(
            query=question,
            chunks=chunks,
            repository_id=repository_id,
            limit=6,
            rerank=True,
            include_parent_context=True,
            include_graph_context=use_graph_context,
            dependency_graph=data["dependency_graph"],
            function_call_graph=record.get("function_call_graph"),
            query_mode="adaptive",
        )
        retrieval_mode = (
            "hybrid-graph-adaptive"
            if use_graph_context
            else "hybrid-adaptive"
        )
    except Exception:
        # A useful answer is still possible if Qdrant or the embedding service is unavailable.
        results = get_cached_bm25_searcher(
            repository_id,
            chunks,
        ).search(question, limit=6)
        retrieval_mode = "bm25-fallback"

    answer, generation_mode, generation_note = generate_answer(question, results)
    citations = [
        {
            "file_path": item["file_path"], "start_line": item["start_line"],
            "end_line": item["end_line"], "name": item["name"], "chunk_id": item["chunk_id"],
        }
        for item in results
    ]
    response = {
        "answer": answer,
        "citations": citations,
        "retrieval_mode": f"{retrieval_mode}/{generation_mode}",
        "generation_note": generation_note,
    }
    append_chat_history(repository_id, question, response)
    return response
