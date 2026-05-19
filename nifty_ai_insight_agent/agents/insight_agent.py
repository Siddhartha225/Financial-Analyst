from __future__ import annotations

import pandas as pd

from nifty_ai_insight_agent.agents.summary_agent import SummaryAgent
from nifty_ai_insight_agent.analysis.indicators import add_indicators, latest_metrics
from nifty_ai_insight_agent.analysis.patterns import detect_patterns


class InsightAgent:
    """Stateless agent that converts OHLCV data into metrics, patterns, and summaries."""

    def __init__(self, summary_agent: SummaryAgent | None = None) -> None:
        self._summary_agent = summary_agent or SummaryAgent()

    def analyze(
        self,
        ticker: str,
        data: pd.DataFrame,
        company_name: str | None = None,
        industry: str | None = None,
        market_context: dict | None = None,
    ) -> dict[str, object]:
        indicator_data = add_indicators(data)
        metrics = latest_metrics(indicator_data)
        patterns = detect_patterns(indicator_data)
        summary = self._summary_agent.summarize(
            ticker=ticker,
            metrics=metrics,
            patterns=patterns,
            company_name=company_name,
            industry=industry,
            market_context=market_context,
        )

        return {
            "ticker": ticker,
            "metrics": metrics,
            "patterns": patterns,
            "summary": summary,
            "metadata": {
                "records": len(data),
                "start_date": data["date"].iloc[0].date().isoformat(),
                "end_date": data["date"].iloc[-1].date().isoformat(),
            },
        }
