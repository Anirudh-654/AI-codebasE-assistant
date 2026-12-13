
from app.vector_store.multi_query import generate_multiple_queries


test_queries = [
    "How does authentication work in the application?",
    "How is authorization implemented?",
    "Where are database models defined?",
    "How are API endpoints handled?"
]


for query in test_queries:

    print("\n===================================")
    print("Original Query:", query)

    generated_queries = generate_multiple_queries(query)

    print("\nGenerated Queries:")

    for index, generated_query in enumerate(
        generated_queries,
        start=1
    ):
        print(index, generated_query)
    