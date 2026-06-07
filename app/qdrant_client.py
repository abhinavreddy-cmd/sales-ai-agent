from qdrant_client import QdrantClient
from app.config import settings
from openai import OpenAI
from qdrant_client.http.models import PointStruct

# OpenAI client
client_oa = OpenAI(api_key=settings.OPENAI_API_KEY)

_qdrant = None


def get_client() -> QdrantClient:
    global _qdrant
    if _qdrant is None:
        _qdrant = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            timeout=60,
            prefer_grpc=False
        )
    return _qdrant


def embed_text(text: str) -> list[float]:
    if not text:
        return []

    response = client_oa.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding


def search_similar(query_text: str, top_k: int = 5) -> list[dict]:
    if not query_text:
        return []

    client = get_client()
    vector = embed_text(query_text)

    result = client.query_points(
        collection_name="boats",
        query=vector,
        limit=top_k
    )

    boats = []
    for r in result.points:
        payload = r.payload or {}
        payload["score"] = r.score
        boats.append(payload)

    return boats


def upsert_points(points: list[PointStruct]) -> None:
    client = get_client()
    client.upload_points(
        collection_name="boats",
        points=points
    )
