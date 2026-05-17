from __future__ import annotations

from nifty_ai_insight_agent.analysis.indicators import add_indicators
from nifty_ai_insight_agent.analysis.patterns import detect_patterns

from tests.conftest import make_price_frame


def test_detect_patterns_finds_uptrend_alignment() -> None:
    frame = make_price_frame()
    indicators = add_indicators(frame)

    patterns = detect_patterns(indicators)
    names = {pattern["name"] for pattern in patterns}

    assert "uptrend_alignment" in names
    assert "overbought_rsi" in names

