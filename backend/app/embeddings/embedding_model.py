
from sentence_transformers import SentenceTransformer
from functools import lru_cache

# Load the pretrained embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

@lru_cache
def get_model() -> SentenceTransformer:
    """Load the model only when indexing or semantic search is requested."""
    return SentenceTransformer(MODEL_NAME)


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical embedding.
    """

    embedding = get_model().encode(text)

    return embedding.tolist()


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert multiple texts into numerical embeddings.
    """

    embeddings = get_model().encode(texts)

    return embeddings.tolist()


def generate_chunk_embeddings(chunks: list[dict]) -> list[list[float]]:
    """
    Generate embeddings for repository code chunks.
    """

    if not chunks:
        return []

    texts = [
        chunk["code"]
        for chunk in chunks
    ]

    embeddings = get_model().encode(
        texts,
        batch_size=32,
        show_progress_bar=True
    )

    return embeddings.tolist()
