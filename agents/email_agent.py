# Email Reporting Agent
import smtplib
from email.message import EmailMessage
from typing import List, Dict, Any, Optional
from config import SENDER_EMAIL, SENDER_NAME, SENDER_PASSKEY, RECEIVER_EMAIL

def send_email_report(subject: str, body: str, attachments: Optional[List[Dict[str, Any]]] = None) -> dict:
    """Send bug report via email with optional attachments."""
    if not (SENDER_EMAIL and SENDER_PASSKEY and RECEIVER_EMAIL):
        return {"status": "error", "message": "Email configuration not set up. Please configure SENDER_EMAIL, SENDER_PASSKEY, and RECEIVER_EMAIL in .env file"}

    attachments = attachments or []

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"{SENDER_NAME} <{SENDER_EMAIL}>" if SENDER_NAME else SENDER_EMAIL
        msg["To"] = RECEIVER_EMAIL
        msg.set_content(body)

        for attachment in attachments:
            if not attachment:
                continue
            filename = attachment.get("filename", "attachment")
            content = attachment.get("content", b"")
            mime_type = attachment.get("mime_type", "application/octet-stream")

            maintype, subtype = mime_type.split("/", 1) if "/" in mime_type else ("application", "octet-stream")
            if isinstance(content, str):
                data = content.encode("utf-8")
            else:
                data = content

            msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=filename)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(SENDER_EMAIL, SENDER_PASSKEY)
            smtp.send_message(msg)

        return {"status": "success", "message": "Email sent successfully"}
    except Exception as e:
        print(f"⚠️ Error in send_email_report: {e}")
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": str(e)}