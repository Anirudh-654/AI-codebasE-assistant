
from app.vector_store.query_rewriter import rewrite_query


queries = [
    "Where is student authentication implemented?",
    "Where are database models defined?",
    "How are API endpoints handled?",
    "Where is addition implemented?"
]


for query in queries:

    print("\n================================")
    print("Original Query:", query)

    rewritten = rewrite_query(query)

    print("\nRewritten Queries:")

    for index, rewritten_query in enumerate(rewritten, start=1):
        print(index, rewritten_query)
