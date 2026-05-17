from __future__ import annotations


class SummaryAgent:
    """Stateless deterministic summary generator."""

    def summarize(
        self,
        ticker: str,
        metrics: dict[str, float | str | None],
        patterns: list[dict[str, str]],
    ) -> str:
        close = metrics.get("latest_close")
        return_pct = metrics.get("one_year_return_pct")
        volatility = metrics.get("annualized_volatility_pct")
        rsi = metrics.get("rsi_14")

        direction = "flat"
        if isinstance(return_pct, float) and return_pct > 5:
            direction = "positive"
        elif isinstance(return_pct, float) and return_pct < -5:
            direction = "negative"

        pattern_text = self._pattern_phrase(patterns)
        return (
            f"{ticker} shows a {direction} 1-year profile with latest close at {close}, "
            f"1-year return of {return_pct}%, 20-day annualized volatility of {volatility}%, "
            f"and RSI at {rsi}. {pattern_text} This is informational analysis, not investment advice."
        )

    def _pattern_phrase(self, patterns: list[dict[str, str]]) -> str:
        if not patterns:
            return "No major technical pattern was detected from the latest session."

        bullish = sum(1 for pattern in patterns if pattern.get("direction") == "bullish")
        bearish = sum(1 for pattern in patterns if pattern.get("direction") == "bearish")
        top_names = ", ".join(pattern["name"] for pattern in patterns[:3])

        if bullish > bearish:
            bias = "bullish"
        elif bearish > bullish:
            bias = "bearish"
        else:
            bias = "mixed"

        return f"Detected signals are {bias}, led by {top_names}."

