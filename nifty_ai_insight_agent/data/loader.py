from __future__ import annotations

from io import BytesIO, StringIO

import pandas as pd

from nifty_ai_insight_agent.core.errors import MarketDataError
from nifty_ai_insight_agent.data.validators import validate_price_data


def load_csv_bytes(content: bytes, minimum_records: int = 30) -> pd.DataFrame:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        frame = pd.read_csv(BytesIO(content))
    else:
        frame = pd.read_csv(StringIO(text))
    return validate_price_data(frame, minimum_records=minimum_records)


def load_csv_path(path: str, minimum_records: int = 30) -> pd.DataFrame:
    return validate_price_data(pd.read_csv(path), minimum_records=minimum_records)


def fetch_yfinance_history(
    ticker: str,
    period: str = "1y",
    interval: str = "1d",
    minimum_records: int = 30,
) -> pd.DataFrame:
    """Fetch OHLCV history with yfinance when the optional dependency is installed."""

    try:
        import yfinance as yf
    except ImportError as exc:
        raise MarketDataError(
            "Live market data requires the optional yfinance dependency. "
            "Install requirements-market-data.txt."
        ) from exc

    history = yf.Ticker(ticker).history(period=period, interval=interval, auto_adjust=False)
    if history.empty:
        raise MarketDataError(f"No market data returned for ticker {ticker}.")

    history = history.reset_index()
    history = history.rename(
        columns={
            "Date": "date",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Volume": "volume",
        }
    )
    history = history.dropna(subset=["open", "high", "low", "close", "volume"])
    return validate_price_data(history, minimum_records=minimum_records)
