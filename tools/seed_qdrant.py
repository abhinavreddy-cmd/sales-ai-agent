"""
Usage:
  python tools/seed_qdrant.py --csv data/boats.csv
This script reads a CSV of boats, creates embedding vectors using OpenAI, and upserts into Qdrant.
CSV must have headers: id,name,type,price,color,size,location,link,description
"""
import csv
import argparse
from app.qdrant_client import embed_text, upsert_points
from app.config import settings

def seed_from_csv(csv_path):
    points = []
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = " ".join([row.get(k, "") for k in ("name", "type", "description", "color", "location", "price")])
            vector = embed_text(text)
            payload = {
                "id": row["id"],
                "name": row.get("name"),
                "type": row.get("type"),
                "price": float(row["price"]) if row.get("price") else None,
                "color": row.get("color"),
                "location": row.get("location"),
                "link": row.get("link"),
                "description": row.get("description", "")
            }
            points.append({"id": row["id"], "vector": vector, "payload": payload})
    # Upsert in batches
    batch_size = 64
    for i in range(0, len(points), batch_size):
        upsert_points(points[i:i+batch_size])
    print("Seed complete. Total:", len(points))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to boats.csv")
    args = parser.parse_args()
    seed_from_csv(args.csv)
