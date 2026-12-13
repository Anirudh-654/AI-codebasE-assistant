
import re


def generate_multiple_queries(query: str) -> list[str]:
    """
    Generate diverse search perspectives
    using rule-based query templates.
    """

    normalized_query = query.lower()

    queries = [query]

    # Authorization-related queries
    if re.search(r"\b(authorization|permission|role)\b", normalized_query):
        queries.extend([
            "Find role-based access control logic",
            "Find permission checking middleware",
            "Find admin student and faculty authorization",
            "Find protected routes and access restrictions"
        ])

    # Authentication-related queries
    elif re.search(r"\b(authentication|login|auth)\b", normalized_query):
        queries.extend([
            "Find authentication middleware and functions",
            "Find JWT token verification and validation logic",
            "Find code that protects application routes",
            "Find user login and session management logic"
        ])

    # Addition-related queries
    elif re.search(r"\b(addition|add|sum)\b", normalized_query):
        queries.extend([
            "Find functions that add two numbers",
            "Find arithmetic addition operations",
            "Find code that calculates the sum of values",
            "Find methods implementing addition"
        ])

    # Subtraction-related queries
    elif re.search(r"\b(subtraction|subtract|minus|difference)\b", normalized_query):
        queries.extend([
            "Find functions that subtract two numbers",
            "Find arithmetic subtraction operations",
            "Find code that calculates the difference between values",
            "Find methods implementing subtraction"
        ])

    # Multiplication-related queries
    elif re.search(r"\b(multiplication|multiply|product)\b", normalized_query):
        queries.extend([
            "Find functions that multiply two numbers",
            "Find arithmetic multiplication operations",
            "Find code that calculates the product of values",
            "Find methods implementing multiplication"
        ])

    # Division-related queries
    elif re.search(r"\b(division|divide|quotient)\b", normalized_query):
        queries.extend([
            "Find functions that divide two numbers",
            "Find arithmetic division operations",
            "Find code that calculates the quotient",
            "Find methods implementing division"
        ])

    # Database-related queries
    elif any(
        word in normalized_query
        for word in ["database", "model", "schema"]
    ):
        queries.extend([
            "Find database models and schemas",
            "Find MongoDB collections and Mongoose models",
            "Find database queries and operations",
            "Find data validation and model definitions"
        ])

    # API-related queries
    elif any(
        word in normalized_query
        for word in ["api", "endpoint", "route"]
    ):
        queries.extend([
            "Find API route definitions",
            "Find request handlers and controllers",
            "Find HTTP methods and endpoint implementations",
            "Find API middleware and request validation"
        ])

    # Remove duplicates while preserving order.
    return list(dict.fromkeys(queries))
