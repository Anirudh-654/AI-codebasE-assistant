
from app.ingestion.repository_pipeline import process_repository
from app.vector_store.semantic_search import search_code
from app.vector_store.bm25_search import (
    BM25CodeSearch,
    expand_query,
    tokenize_code
)

repository = process_repository("test_repository")
chunks = repository["chunks"]

query = "Where is the addition of two numbers implemented?"

# Semantic search
semantic_results = search_code(query=query, limit=5)

# BM25 search
bm25_engine = BM25CodeSearch(chunks)

bm25_results = bm25_engine.search(
    query=query,
    limit=5
)

print("\n========== SEMANTIC SEARCH ==========")

for rank, result in enumerate(semantic_results, start=1):
    print(
        rank,
        result["name"],
        result["file_path"],
        round(result["score"], 4)
    )

print("\n========== BM25 SEARCH ==========")

for rank, result in enumerate(bm25_results, start=1):
    print(
        rank,
        result["name"],
        result["file_path"],
        round(result["bm25_score"], 4)
    )

# Diagnostic 1: Expanded query
query_tokens = expand_query(query)

print("\n========== EXPANDED QUERY ==========")
print(query_tokens)

# Diagnostic 2: Raw BM25 scores
raw_scores = bm25_engine.bm25.get_scores(query_tokens)

print("\n========== BM25 RAW SCORES ==========")

for index, score in enumerate(raw_scores):
    print(
        chunks[index]["name"],
        "->",
        score
    )

# Diagnostic 3: Indexed document tokens
print("\n========== BM25 DOCUMENT TOKENS ==========")

for chunk in chunks:
    print(
        chunk["name"],
        "->",
        tokenize_code(chunk["code"])
    )
