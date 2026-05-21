from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

logging.basicConfig(level=logging.WARNING, format="%(name)s %(levelname)s: %(message)s")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from nifty_ai_insight_agent.workflows.weekly import run_weekly_nifty_workflow


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the weekly NIFTY 50 agentic workflow.")
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--period", default="1y")
    parser.add_argument("--interval", default="1d")
    parser.add_argument("--email", action="store_true", help="Send the report via email after generation.")
    parser.add_argument("--recipient", default=None, help="Email recipient (overrides NIFTY_AGENT_EMAIL_RECIPIENT).")
    args = parser.parse_args()

    recipient: str | None = None
    if args.email:
        from nifty_ai_insight_agent.core.config import get_settings
        recipient = args.recipient or get_settings().email_recipient
        if not recipient:
            print("Error: --recipient or NIFTY_AGENT_EMAIL_RECIPIENT required when --email is set.")
            sys.exit(1)

    metadata = run_weekly_nifty_workflow(
        output_dir=Path(args.output_dir),
        period=args.period,
        interval=args.interval,
        email_recipient=recipient,
    )

    print(f"Report written: {metadata['report_path']}")
    print(f"Stocks analyzed: {metadata['stocks_analyzed']}")
    print(f"Fetch failures: {metadata['fetch_failures']}")

    if metadata.get("email_sent"):
        print(f"Email sent to: {', '.join(metadata['email_recipients'])}")
    elif "email_error" in metadata:
        print(f"Email not sent: {metadata['email_error']}")


if __name__ == "__main__":
    main()
