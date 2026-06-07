import imaplib
import email
from email.policy import default
from app.config import settings
import json
from app.clean_email_payload import clean_email_payload
from app.models import EmailIn


def connect():
    mail = imaplib.IMAP4_SSL(settings.IMAP_HOST, settings.IMAP_PORT)
    mail.login(settings.EMAIL, settings.APP_PW)
    return mail


def read_latest_email(mail, folder="INBOX"):
    mail.select(folder)

    typ, data = mail.search(None, "ALL")
    if typ != "OK" or not data[0]:
        return None

    latest_id = data[0].split()[-1]

    typ, msg_data = mail.fetch(latest_id, "(RFC822)")
    if typ != "OK":
        return None

    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email, policy=default)

    sender = msg.get("From")
    subject = msg.get("Subject")
    message_id = msg.get("Message-ID")

    body = ""
    for part in msg.walk():
        if part.get_content_type() == "text/plain":
            charset = part.get_content_charset() or "utf-8"
            body = part.get_payload(decode=True).decode(charset, errors="replace")
            break

    # Build dict
    raw_data = {
        "sender": sender,
        "subject": subject,
        "body": body.strip(),
        "message_id": message_id
    }

    # Convert dict → EmailIn
    email_obj = EmailIn(**raw_data)

    # Clean it
    cleaned = clean_email_payload(email_obj)

    return cleaned
