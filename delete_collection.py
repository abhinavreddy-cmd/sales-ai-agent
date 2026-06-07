from qdrant_client import QdrantClient
from app.config import settings

client = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY
)

client.delete_collection("boats")
print("Deleted Qdrant collection: boats")
