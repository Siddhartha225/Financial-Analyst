from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path


class EmailConfigurationError(Exception):
    """Raised when SMTP settings are not available."""


def send_report_email(
    recipient: str,
    subject: str,
    body: str,
    attachment_path: Path,
) -> None:
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM", smtp_user or "")

    if not smtp_host or not smtp_user or not smtp_password or not sender:
        raise EmailConfigurationError(
            "SMTP_HOST, SMTP_USER, SMTP_PASSWORD, and SMTP_FROM or SMTP_USER are required."
        )

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)
    message.add_attachment(
        attachment_path.read_bytes(),
        maintype="text",
        subtype="markdown",
        filename=attachment_path.name,
    )

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(message)

