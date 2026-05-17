from __future__ import annotations

from nifty_ai_insight_agent.analysis.indicators import add_indicators, latest_metrics

from tests.conftest import make_price_frame


def test_add_indicators_calculates_latest_metrics() -> None:
    frame = make_price_frame()

    indicators = add_indicators(frame)
    metrics = latest_metrics(indicators)

    assert "sma_20" in indicators.columns
    assert "rsi_14" in indicators.columns
    assert metrics["latest_close"] == 179.0
    assert metrics["one_year_return_pct"] == 79.0
    assert metrics["sma_20"] is not None
    assert metrics["rsi_14"] == 100.0

