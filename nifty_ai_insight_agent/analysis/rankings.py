from __future__ import annotations

import pandas as pd

from nifty_ai_insight_agent.analysis.indicators import add_indicators, latest_metrics


def rank_stocks(stock_frames: dict[str, pd.DataFrame]) -> list[dict[str, float | int | str | None]]:
    """Rank stocks by return, momentum, volatility, and simple risk-adjusted score."""

    rows: list[dict[str, float | int | str | None]] = []
    for ticker, frame in stock_frames.items():
        indicators = add_indicators(frame)
        metrics = latest_metrics(indicators)
        return_pct = metrics["one_year_return_pct"]
        volatility_pct = metrics["annualized_volatility_pct"]
        risk_adjusted = None
        if isinstance(return_pct, float) and isinstance(volatility_pct, float) and volatility_pct:
            risk_adjusted = round(return_pct / volatility_pct, 4)

        rows.append(
            {
                "ticker": ticker,
                "one_year_return_pct": return_pct,
                "annualized_volatility_pct": volatility_pct,
                "rsi_14": metrics["rsi_14"],
                "risk_adjusted_score": risk_adjusted,
            }
        )

    ranked = sorted(
        rows,
        key=lambda row: (
            row["risk_adjusted_score"] is not None,
            row["risk_adjusted_score"] or float("-inf"),
        ),
        reverse=True,
    )
    for index, row in enumerate(ranked, start=1):
        row["rank"] = index
    return ranked

