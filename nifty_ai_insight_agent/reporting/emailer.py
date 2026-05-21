from __future__ import annotations

import base64
from pathlib import Path

import requests

from nifty_ai_insight_agent.core.config import get_settings


class EmailConfigurationError(Exception):
    """Raised when Brevo email settings are not available."""


class EmailDeliveryError(Exception):
    """Raised when the Brevo API returns an error."""


_BREVO_SEND_URL = "https://api.brevo.com/v3/smtp/email"


def send_report_email(
    recipients: list[str],
    subject: str,
    body: str,
    attachment_path: Path,
    *,
    sender: str | None = None,
    sender_name: str | None = None,
) -> None:
    settings = get_settings()
    api_key = settings.brevo_api_key
    sender_email = sender or settings.email_sender
    resolved_sender_name = sender_name or settings.email_sender_name

    if not api_key:
        raise EmailConfigurationError("NIFTY_AGENT_BREVO_API_KEY is required.")
    if not sender_email:
        raise EmailConfigurationError("NIFTY_AGENT_EMAIL_SENDER is required.")

    encoded_attachment = base64.b64encode(attachment_path.read_bytes()).decode()

    payload = {
        "sender": {"name": resolved_sender_name, "email": sender_email},
        "to": [{"email": r} for r in recipients],
        "subject": subject,
        "textContent": body,
        "attachment": [{"content": encoded_attachment, "name": attachment_path.name}],
    }

    response = requests.post(
        _BREVO_SEND_URL,
        json=payload,
        headers={"api-key": api_key, "Content-Type": "application/json"},
        timeout=30,
    )

    if not response.ok:
        raise EmailDeliveryError(
            f"Brevo API error {response.status_code}: {response.text}"
        )
