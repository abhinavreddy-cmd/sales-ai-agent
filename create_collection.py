from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams,Distance
from app.config import settings

client = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY
)


client.create_collection(
    collection_name="boats",
    vectors_config=VectorParams(
        size=1536,
        distance=Distance.COSINE
    )
)


print("Created collection 'boats' (no schema). Qdrant will infer payload automatically.")
