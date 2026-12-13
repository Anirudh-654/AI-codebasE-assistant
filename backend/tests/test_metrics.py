
from app.evaluation.metrics import (
    recall_at_k,
    reciprocal_rank,
    mean_reciprocal_rank
)

results = [
    {"name": "multiply"},
    {"name": "app.py"},
    {"name": "add"},
    {"name": "App"}
]

relevant = ["add"]

print("Recall@3:", recall_at_k(results, relevant, k=3))
print("Recall@2:", recall_at_k(results, relevant, k=2))
print("Reciprocal Rank:", reciprocal_rank(results, relevant))

# Test MRR with three queries
all_results = [
    [{"name": "add"}, {"name": "multiply"}],
    [{"name": "multiply"}, {"name": "add"}],
    [{"name": "subtract"}, {"name": "App"}]
]

all_relevant = [
    ["add"],
    ["add"],
    ["add"]
]

print(
    "Mean Reciprocal Rank:",
    mean_reciprocal_rank(all_results, all_relevant)
)
