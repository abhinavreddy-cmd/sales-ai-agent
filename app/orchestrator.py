# app/orchestrator.py  -> update handle_email function
import uuid
from app.models import EmailIn
from app.llm_client import detect_intent, generate_reply
from app.qdrant_client import search_similar
from app.snowflake_client import fetch_boats_by_ids, log_email
from app.mailer import send_email
def handle_email(email: EmailIn):
    # 1. Detect intent
    intent = detect_intent(email.body)
    print("Detected intent:", intent)

    # If NOT boat related → stop processing
    if intent != "boat_related":
        print("Not Related to Boat")
        return

    # 2. Qdrant search
    qhits = search_similar(email.body, top_k=5)
    print("Qdrant Hits:", qhits)

    ids = [h.get("boat_id") for h in qhits if h.get("boat_id")]

    # 3. Fetch boats from Snowflake
    boats = []
    if ids:
        boats = fetch_boats_by_ids(ids)

    # 4. Generate reply

    reply = generate_reply(intent, email.body, boats)

    # 5. Send reply email
    print("++++++++++++",reply)
    subject = f"Re: {email.subject}"
    print(subject)
    to_address = to_address = email.sender.strip()
    print(to_address)
    send_email(to_address, subject, reply)

    # 6. Log to Snowflake
    email_id = email.message_id or str(uuid.uuid4())
    boat_ids = [b.get("id") if isinstance(b, dict) else getattr(b, "id", None) for b in boats]

    # log_email(email_id, to_address, intent, boat_ids, reply)

    return {
        "email_id": email_id,
        "intent": intent,
        "boats": boats,
        "reply": reply
    }
