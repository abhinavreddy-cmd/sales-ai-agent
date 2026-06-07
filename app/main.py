from fastapi import FastAPI, HTTPException
from app.models import EmailIn
from app.orchestrator import handle_email
from app.gmail import connect,read_latest_email
from app.clean_email_payload import clean_email_payload

app = FastAPI(title="AI Agent - Ingest")


@app.post("/ingest_email")
async def ingest(email: EmailIn):
    try:
        mail = connect()
        email = read_latest_email(mail)
        print(email)
        print(email.subject)
        result = handle_email(email)
       
        # print(email)

        # result = handle_email(email)
        return {"status": "ok", **result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Optional health
@app.get("/health")
async def health():
    return {"status": "ok"}
