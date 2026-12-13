
from app.embeddings.embedding_model import (
    generate_embedding,
    generate_embeddings
)

code = """
def add(a, b):
    return a + b
"""

embedding = generate_embedding(code)

print("Single embedding generated!")
print("Vector dimensions:", len(embedding))
print("First 10 values:", embedding[:10])


# Test multiple embeddings
texts = [
    "def add(a, b): return a + b",
    "def multiply(a, b): return a * b",
    "def subtract(a, b): return a - b"
]

embeddings = generate_embeddings(texts)

print("\nMultiple embeddings generated!")
print("Number of embeddings:", len(embeddings))
print("Dimensions of each embedding:", len(embeddings[0]))
