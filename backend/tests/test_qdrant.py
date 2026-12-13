from qdrant_client import QdrantClient

# Connect to local Qdrant server
client = QdrantClient(
    url="http://localhost:6333"
)

# Check connection
print("Qdrant connection successful!")

# Display existing collections
collections = client.get_collections()

print("Available collections:")
print(collections)