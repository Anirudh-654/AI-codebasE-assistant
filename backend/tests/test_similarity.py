
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

code_snippets = [
    "def add(a, b): return a + b",
    "def sum_numbers(x, y): return x + y",
    "def multiply(a, b): return a * b"
]

embeddings = model.encode(code_snippets)

similarity_matrix = cos_sim(embeddings, embeddings)

print("Cosine Similarity Matrix:\n")
print(similarity_matrix)

print("\nComparison:")
print(
    "Add vs Sum:",
    similarity_matrix[0][1].item()
)

print(
    "Add vs Multiply:",
    similarity_matrix[0][2].item()
)
