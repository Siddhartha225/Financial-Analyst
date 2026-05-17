from __future__ import annotations

import math

import pandas as pd


def _safe_float(value: object) -> float | None:
    if value is None or pd.isna(value):
        return None
    number = float(value)
    if math.isinf(number) or math.isnan(number):
        return None
    return round(number, 4)


def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    """Return price data with common technical indicators added."""

    frame = data.copy()
    close = frame["close"]

    frame["daily_return"] = close.pct_change()
    frame["sma_20"] = close.rolling(window=20, min_periods=20).mean()
    frame["sma_50"] = close.rolling(window=50, min_periods=50).mean()
    frame["ema_12"] = close.ewm(span=12, adjust=False).mean()
    frame["ema_26"] = close.ewm(span=26, adjust=False).mean()
    frame["macd"] = frame["ema_12"] - frame["ema_26"]
    frame["macd_signal"] = frame["macd"].ewm(span=9, adjust=False).mean()
    frame["macd_histogram"] = frame["macd"] - frame["macd_signal"]

    rolling_std = close.rolling(window=20, min_periods=20).std()
    frame["bollinger_upper"] = frame["sma_20"] + (rolling_std * 2)
    frame["bollinger_lower"] = frame["sma_20"] - (rolling_std * 2)

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(window=14, min_periods=14).mean()
    loss = (-delta.clip(upper=0)).rolling(window=14, min_periods=14).mean()
    rs = gain / loss.replace(0, pd.NA)
    frame["rsi_14"] = 100 - (100 / (1 + rs))
    frame.loc[(loss == 0) & (gain > 0), "rsi_14"] = 100

    frame["volatility_20"] = frame["daily_return"].rolling(window=20, min_periods=20).std() * (252**0.5)
    frame["volume_sma_20"] = frame["volume"].rolling(window=20, min_periods=20).mean()
    return frame


def latest_metrics(indicator_data: pd.DataFrame) -> dict[str, float | str | None]:
    latest = indicator_data.iloc[-1]
    as_of = pd.Timestamp(latest["date"]).date().isoformat()
    first_close = float(indicator_data["close"].iloc[0])
    latest_close = float(latest["close"])
    total_return = ((latest_close / first_close) - 1) * 100

    high_52w = float(indicator_data["high"].max())
    low_52w = float(indicator_data["low"].min())
    drawdown = ((latest_close / high_52w) - 1) * 100

    return {
        "as_of": as_of,
        "latest_close": _safe_float(latest_close),
        "one_year_return_pct": _safe_float(total_return),
        "annualized_volatility_pct": _safe_float(latest["volatility_20"] * 100),
        "rsi_14": _safe_float(latest["rsi_14"]),
        "macd": _safe_float(latest["macd"]),
        "macd_signal": _safe_float(latest["macd_signal"]),
        "sma_20": _safe_float(latest["sma_20"]),
        "sma_50": _safe_float(latest["sma_50"]),
        "bollinger_upper": _safe_float(latest["bollinger_upper"]),
        "bollinger_lower": _safe_float(latest["bollinger_lower"]),
        "volume_vs_20d_avg_pct": _safe_float(
            ((latest["volume"] / latest["volume_sma_20"]) - 1) * 100
            if latest["volume_sma_20"]
            else None
        ),
        "high_52w": _safe_float(high_52w),
        "low_52w": _safe_float(low_52w),
        "drawdown_from_52w_high_pct": _safe_float(drawdown),
    }
