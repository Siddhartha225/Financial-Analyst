from __future__ import annotations

import sys
from datetime import date, timedelta
from types import SimpleNamespace

import pandas as pd

from nifty_ai_insight_agent.data.loader import fetch_yfinance_history


def test_fetch_yfinance_history_drops_incomplete_live_rows(monkeypatch) -> None:
    start = date(2026, 1, 1)
    rows = [
        {
            "Date": start + timedelta(days=index),
            "Open": 100 + index,
            "High": 101 + index,
            "Low": 99 + index,
            "Close": 100.5 + index,
            "Volume": 1_000_000,
        }
        for index in range(30)
    ]
    rows.append(
        {
            "Date": start + timedelta(days=30),
            "Open": 130,
            "High": 131,
            "Low": 129,
            "Close": None,
            "Volume": 1_000_000,
        }
    )

    class FakeTicker:
        def __init__(self, ticker: str) -> None:
            self.ticker = ticker

        def history(self, **kwargs) -> pd.DataFrame:
            return pd.DataFrame(rows).set_index("Date")

    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(Ticker=FakeTicker))

    frame = fetch_yfinance_history("RELIANCE.NS", minimum_records=30)

    assert len(frame) == 30
    assert frame["close"].isna().sum() == 0
