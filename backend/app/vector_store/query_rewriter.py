
import re


QUERY_EXPANSIONS = {
    "authentication": [
        "auth",
        "login",
        "verify token",
        "authenticate",
        "protect"
    ],
    "authorization": [
        "permission",
        "access control",
        "role based access",
        "admin",
        "student",
        "faculty"
    ],
    "database": [
        "mongodb",
        "mongoose",
        "schema",
        "model",
        "query"
    ],
    "api": [
        "endpoint",
        "route",
        "controller",
        "request handler"
    ],
    "addition": [
        "add",
        "sum",
        "plus"
    ],
    "multiplication": [
        "multiply",
        "product"
    ],
    "search": [
        "find",
        "lookup",
        "query"
    ]
}


def rewrite_query(query: str) -> list[str]:
    """
    Generate alternative queries using predefined terminology.
    """

    normalized_query = query.lower()

    rewritten_queries = [query]

    for keyword, expansions in QUERY_EXPANSIONS.items():

        if re.search(
            r"\b" + re.escape(keyword) + r"\b",
            normalized_query
        ):

            for expansion in expansions:
                rewritten_queries.append(
                    f"{query} {expansion}"
                )

    # Remove duplicate queries while preserving order.
    rewritten_queries = list(dict.fromkeys(rewritten_queries))

    return rewritten_queries
