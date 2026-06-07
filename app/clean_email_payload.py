import re
import html
from app.models import EmailIn

def clean_email_payload(email: EmailIn, mode: str = "normalize") -> EmailIn:
    """
    Clean and normalize an EmailIn object without converting it into a dict.

    mode:
        - "normalize": keep paragraphs, reduce extra newlines
        - "singleline": convert all newlines to spaces
        - "remove_all": remove all line breaks
    """

    raw_sender = email.sender or ""
    subject = (email.subject or "").strip()
    body = (email.body or "").strip()
    message_id = email.message_id

    # 1️⃣ Extract clean sender email ("Name <email>")
    match = re.search(r"<([^>]+)>", raw_sender)
    sender_email = match.group(1).strip() if match else raw_sender.strip()

    # 2️⃣ Remove markdown emphasis: *text* → text
    body = re.sub(r"\*(.*?)\*", r"\1", body)
    body = body.replace("\n", " ")
    body = body.replace("\r", " ")
    # 3️⃣ Convert HTML entities
    body = html.unescape(body)

    # 4️⃣ Convert CRLF → LF
    body = body.replace("\r\n", "\n")

    # 5️⃣ Handle newlines based on mode
    if mode == "normalize":
        body = re.sub(r"\n{3,}", "\n\n", body)  # collapse 3+ newlines → 2
        body = re.sub(r"[ \t]+", " ", body)

    elif mode == "singleline":
        body = body.replace("\n", " ")
        body = re.sub(r" {2,}", " ", body)

    elif mode == "remove_all":
        body = body.replace("\n", "")
        body = re.sub(r" {2,}", " ", body)

    # 6️⃣ Final cleanup
    body = body.strip()

    # ⭐ 7️⃣ Return NEW EmailIn object (not a dict)
    return EmailIn(
        sender=sender_email,
        subject=subject,
        body=body,
        message_id=message_id
    )
