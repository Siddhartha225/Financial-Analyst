from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from nifty_ai_insight_agent.core.config import get_settings


@pytest.fixture(autouse=True)
def disable_external_ai_calls(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("NIFTY_AGENT_OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("NIFTY_AGENT_GROQ_API_KEY", raising=False)
    monkeypatch.setenv("NIFTY_AGENT_AI_SUMMARY_PROVIDER", "local")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def make_price_frame(days: int = 80, start_price: float = 100.0, step: float = 1.0) -> pd.DataFrame:
    start = date(2025, 1, 1)
    rows = []
    for index in range(days):
        close = start_price + (index * step)
        rows.append(
            {
                "date": start + timedelta(days=index),
                "open": close - 0.5,
                "high": close + 1.0,
                "low": close - 1.0,
                "close": close,
                "volume": 1_000_000 + (index * 1_000),
            }
        )
    return pd.DataFrame(rows)


def make_records(days: int = 80, start_price: float = 100.0, step: float = 1.0) -> list[dict[str, object]]:
    records = make_price_frame(days=days, start_price=start_price, step=step).to_dict(orient="records")
    for record in records:
        record["date"] = record["date"].isoformat()
    return records
