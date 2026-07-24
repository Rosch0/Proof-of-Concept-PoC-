"""
Email sending service using smtplib.

Connects to Mailpit SMTP server (no authentication, no TLS)
and sends emails with proper Reply-To headers.
"""
import smtplib
import logging
from email.message import EmailMessage

logger = logging.getLogger(__name__)

SENDER_ADDRESS = "router@message-router.local"


def send_email(
    smtp_host: str,
    smtp_port: int,
    recipient: str,
    subject: str,
    body: str,
    reply_to: str,
) -> None:
    """
    Send an email via SMTP (Mailpit).

    Args:
        smtp_host: SMTP server hostname.
        smtp_port: SMTP server port.
        recipient: Target department email address.
        subject: Email subject line.
        body: Email body text.
        reply_to: Original sender's email (set as Reply-To header).

    Raises:
        smtplib.SMTPException: If the email fails to send.
    """
    msg = EmailMessage()
    msg["From"] = SENDER_ADDRESS
    msg["To"] = recipient
    msg["Subject"] = subject
    msg["Reply-To"] = reply_to
    msg.set_content(body)

    logger.info(
        "Sending email: To=%s, Reply-To=%s, Subject=%s",
        recipient,
        reply_to,
        subject,
    )

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.send_message(msg)

    logger.info("Email sent successfully to %s", recipient)
