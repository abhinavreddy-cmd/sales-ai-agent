import smtplib
from email.message import EmailMessage
from app.config import settings


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send email using Gmail App Password."""

    msg = EmailMessage()
    print(msg)
    msg["From"] = settings.EMAIL     
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(settings.EMAIL, settings.APP_PW)
            smtp.send_message(msg)
        return True

    except Exception as e:
        print("Gmail send error:", e)
        return False
