
from app.vector_store.qdrant_store import (
    create_collection,
    list_collections
)

create_collection()

print("\nAvailable Qdrant collections:")

list_collections()
