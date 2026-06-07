from app.qdrant_client import search_similar

query = "cheaper luxury power boat yeat is 2020"
results = search_similar(query, top_k=3)

for i, boat in enumerate(results, 1):
    print(f"\nResult {i}")
    for k, v in boat.items():
        print(f"{k}: {v}")

