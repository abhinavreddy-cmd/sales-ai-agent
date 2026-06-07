# Sales AI Agent

An autonomous AI-powered sales email agent built for a marine boat dealership. The agent reads incoming customer emails, understands their intent, retrieves relevant boat inventory using semantic search, and replies with a personalized, accurate sales response — all without human intervention.

---

## How It Works

```
Incoming Gmail → Intent Detection (GPT-4o-mini)
                        ↓
              Semantic Search (Qdrant vector DB)
                        ↓
           Fetch Full Boat Details (Snowflake)
                        ↓
          Generate Sales Reply (GPT-4o-mini)
                        ↓
              Send Email (Gmail SMTP)
```

1. **Ingest** — reads the latest email from a Gmail inbox via IMAP
2. **Classify** — uses GPT-4o-mini to determine if the email is boat-related
3. **Search** — embeds the email text and queries a Qdrant vector database for the top matching boats
4. **Enrich** — fetches full boat records (price, specs, availability) from Snowflake
5. **Reply** — generates a friendly, grounded sales response and sends it via Gmail SMTP

Non-boat emails are silently ignored.

---

## Key Features

- **Zero hallucination replies** — the LLM prompt strictly constrains the model to only use the retrieved boat data; it cannot invent specs, prices, or availability
- **Semantic inventory search** — boats are embedded with `text-embedding-3-small` so queries like "affordable center console under 30 ft" match correctly even without keyword overlap
- **Structured pipeline** — clean separation between ingestion, intent detection, retrieval, generation, and delivery
- **Configurable via `.env`** — all credentials and service endpoints are environment-variable driven; nothing is hardcoded
- **FastAPI REST interface** — trigger the pipeline via `POST /ingest_email` or integrate with a scheduler / webhook

---

## Tech Stack

| Layer | Technology |
|---|---|
| API server | FastAPI + Uvicorn |
| LLM (intent + generation) | OpenAI GPT-4o-mini |
| Embeddings | OpenAI text-embedding-3-small |
| Vector database | Qdrant |
| Relational warehouse | Snowflake |
| Email (read) | Gmail IMAP |
| Email (send) | Gmail SMTP |
| CRM (optional) | HubSpot |
| Config management | pydantic-settings |

---

## Project Structure

```
sales-ai-agent/
├── app/
│   ├── main.py               # FastAPI app, /ingest_email + /health endpoints
│   ├── orchestrator.py       # Pipeline coordinator (intent → search → enrich → reply → send)
│   ├── llm_client.py         # OpenAI wrappers: detect_intent(), generate_reply()
│   ├── qdrant_client.py      # Qdrant: embed_text(), search_similar(), upsert_points()
│   ├── snowflake_client.py   # Snowflake: connect(), fetch_boats_by_ids(), log_email()
│   ├── gmail.py              # Gmail IMAP: connect(), read_latest_email()
│   ├── mailer.py             # Gmail SMTP: send_email()
│   ├── clean_email_payload.py# Normalize/sanitize raw email text
│   ├── models.py             # Pydantic models: EmailIn, Boat, OrchestratorResult
│   └── config.py             # pydantic-settings: all env vars in one place
├── tools/
│   ├── seed_qdrant.py        # One-time: seed Qdrant from a local CSV
│   └── seed_qdrant_from_snowflake.py  # One-time: seed Qdrant from Snowflake
├── Snowflake.sql             # DDL: CREATE DATABASE / SCHEMA / TABLE
├── datagenerate.py           # Generate synthetic boat inventory CSV (10k rows)
├── load_marinemax_to_snowflake.py  # Bulk-load CSV into Snowflake
├── create_collection.py      # Create Qdrant "boats" collection
├── delete_collection.py      # Drop Qdrant "boats" collection
├── snowflake_test.py         # Smoke-test Snowflake connection
├── test_qdrant.py            # List Qdrant collections
├── test_search.py            # Run a sample semantic search query
├── test_hubspot.py           # Smoke-test HubSpot API connection
├── requirements.txt
├── .env.example              # All required env vars (copy to .env and fill in)
└── .gitignore
```

---

## Prerequisites

- Python 3.11+
- A [Snowflake](https://www.snowflake.com/) account (free trial works)
- A [Qdrant](https://qdrant.tech/) cluster (free tier cloud or local Docker)
- An [OpenAI](https://platform.openai.com/) API key
- A Gmail account with [App Password](https://myaccount.google.com/apppasswords) enabled (requires 2FA)

---

## Installation

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and fill in all required values
```

---

## Data Setup (one-time)

### 1. Create Snowflake schema and table

Run the DDL in `Snowflake.sql` in your Snowflake worksheet:

```sql
CREATE DATABASE SALES_AGENT;
CREATE SCHEMA SALES_AGENT.DATA;
-- (full CREATE TABLE statement in Snowflake.sql)
```

### 2. Generate and load synthetic boat data

```bash
# Generate a 10k-row synthetic inventory CSV
python datagenerate.py

# Load it into Snowflake
python load_marinemax_to_snowflake.py
```

### 3. Create Qdrant collection and seed it

```bash
# Create the "boats" vector collection
python create_collection.py

# Embed and upload all boats from Snowflake into Qdrant
python tools/seed_qdrant_from_snowflake.py
```

---

## Running the Agent

```bash
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`.

**Trigger the pipeline manually:**

```bash
curl -X POST http://localhost:8000/ingest_email
```

This reads the latest email from the configured Gmail inbox, runs the full pipeline, and sends the reply.

**Health check:**

```bash
curl http://localhost:8000/health
# → {"status": "ok"}
```

**Interactive API docs:** `http://localhost:8000/docs`

---

## Configuration Reference

All settings are loaded from `.env` (see `.env.example`):

| Variable | Description |
|---|---|
| `SNOWFLAKE_*` | Snowflake connection details |
| `OPENAI_API_KEY` | OpenAI API key |
| `QDRANT_URL` | Qdrant cluster URL |
| `QDRANT_API_KEY` | Qdrant API key (optional for local) |
| `EMAIL` | Gmail address used to read and send email |
| `APP_PW` | Gmail App Password (16 characters, no spaces) |
| `HUBSPOT_ACCESS_TOKEN` | HubSpot private app token (optional) |

---

## Author

**Abhinav Reddy**

---

## License

[MIT](LICENSE)
