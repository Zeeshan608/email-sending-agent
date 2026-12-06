import smtplib
from email.message import EmailMessage
from email.utils import formataddr

from email_validator import validate_email, EmailNotValidError
from langchain_core.tools import tool

import config


@tool
def validate_email_tool(email: str) -> dict:
    """Check whether an email address is correctly formatted."""
    try:
        result = validate_email(email, check_deliverability=False)
        return {"valid": True, "email": result.normalized}
    except EmailNotValidError as e:
        return {"valid": False, "error": str(e)}


@tool
def send_email_tool(sender_email: str, receiver_email: str, subject: str, body: str) -> dict:
    """Send an email through SMTP. Only call this after the user has approved the draft."""
    if config.get_missing_settings():
        return {"success": False, "error": "Email settings are missing in the .env file."}

    sender_name = sender_email.split("@")[0].replace(".", " ").replace("_", " ").title()

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr((sender_name, config.SMTP_USERNAME))
    msg["To"] = receiver_email
    msg["Reply-To"] = sender_email
    msg.set_content(body)

    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=30) as server:
            server.starttls()
            server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
            server.send_message(msg)
        return {"success": True}
    except smtplib.SMTPAuthenticationError:
        return {"success": False, "error": "Login failed. Check your Gmail address and App Password."}
    except Exception as e:
        return {"success": False, "error": str(e)}