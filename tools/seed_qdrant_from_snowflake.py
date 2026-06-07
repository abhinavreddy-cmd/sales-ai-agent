from openai import OpenAI
from qdrant_client.http.models import PointStruct

from app.snowflake_client import run_query, connect
from app.qdrant_client import get_client
from app.config import settings


# -----------------------------
# OpenAI Client
# -----------------------------
client_oa = OpenAI(api_key=settings.OPENAI_API_KEY)


# -----------------------------
# Helper: Build clean embedding text
# -----------------------------
def build_embedding_text(row: dict) -> str:
    parts = []

    if row.get("boatname"):
        parts.append(row["boatname"])

    if row.get("brand"):
        parts.append(f"by {row['brand']}")

    if row.get("category") or row.get("type"):
        parts.append(f"{row.get('category', '')} {row.get('type', '')} boat")

    if row.get("year"):
        parts.append(f"year {row['year']}")

    if row.get("price_usd"):
        parts.append(f"price {row['price_usd']} USD")

    if row.get("size_ft"):
        parts.append(f"size {row['size_ft']} feet")

    if row.get("enginetype"):
        parts.append(f"engine {row['enginetype']}")

    if row.get("horsepower"):
        parts.append(f"horsepower {row['horsepower']}")

    if row.get("fueltype"):
        parts.append(f"fuel type {row['fueltype']}")

    if row.get("passenger_capacity"):
        parts.append(f"passenger capacity {row['passenger_capacity']}")

    if row.get("location"):
        parts.append(f"located in {row['location']}")

    if row.get("key_specs"):
        parts.append(row["key_specs"])

    if row.get("description"):
        parts.append(row["description"])

    return ". ".join(parts)



# -----------------------------
# Main Seeder
# -----------------------------
def seed_from_snowflake(batch_size: int = 50):
    print("🚀 Fetching boats from Snowflake...")

    conn = connect()

    query = """
    SELECT
        BOATID,
        BOATNAME,
        BRAND,
        CATEGORY,
        TYPE,
        YEAR,
        PRICE_USD,
        SIZE_FT,
        ENGINETYPE,
        HORSEPOWER,
        FUELTYPE,
        FUELCAPACITY_GAL,
        PASSENGER_CAPACITY,
        KEY_SPECS,
        DESCRIPTION,
        LOCATION,
        AVAILABLE
    FROM SALES_AGENT.DATA.MARINEMAX_BOATS
    """

    rows = run_query(conn, query)
    total = len(rows)
    print(rows)

    print(f"📦 Total boats fetched: {total}")

    if total == 0:
        print("⚠️ No boats found. Exiting.")
        return

    qdrant_client = get_client()

    # -----------------------------
    # Batch processing
    # -----------------------------
    for start in range(0, total, batch_size):
        end = min(start + batch_size, total)
        batch_rows = rows[start:end]

        print(f"🧠 Embedding batch {start} → {end}")

        
        batch_texts = [build_embedding_text(row) for row in batch_rows]

        print("🔎 Sample embedding text:")
        print(batch_texts[0])

        # Generate embeddings
        embedding_response = client_oa.embeddings.create(
            model="text-embedding-3-small",
            input=batch_texts
        )

        embeddings = [e.embedding for e in embedding_response.data]

        points = []

        for offset, (row, vector) in enumerate(zip(batch_rows, embeddings)):
            point_id = start + offset

            payload = {
                "boat_id": row.get("boatid"),
                "name": row.get("boatname"),
                "brand": row.get("brand"),
                "category": row.get("category"),
                "type": row.get("type"),
                "year": row.get("year"),
                "price_usd": float(row.get("price_usd") or 0),
                "size_ft": float(row.get("size_ft") or 0),
                "engine_type": row.get("enginetype"),
                "horsepower": row.get("horsepower"),
                "fuel_type": row.get("fueltype"),
                "fuel_capacity_gal": row.get("fuelcapacity_gal"),
                "passenger_capacity": row.get("passenger_capacity"),
                "location": row.get("location"),
                "available": row.get("available"),
            }

            print(payload)
            points.append(
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload=payload
                )
            )

        # Upload to Qdrant
        qdrant_client.upload_points(
            collection_name="boats",
            points=points
        )

        print(f"✅ Uploaded batch {start} → {end}")

    print("🎉 Done! All boats uploaded to Qdrant successfully.")


# -----------------------------
# Entry point
# -----------------------------
if __name__ == "__main__":
    seed_from_snowflake()
