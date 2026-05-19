from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from nifty_ai_insight_agent.agents.insight_agent import InsightAgent
from nifty_ai_insight_agent.agents.summary_agent import SummaryAgent
from nifty_ai_insight_agent.analysis.rankings import rank_stocks
from nifty_ai_insight_agent.core.config import get_settings
from nifty_ai_insight_agent.core.errors import AgentError
from nifty_ai_insight_agent.data.loader import fetch_yfinance_history
from nifty_ai_insight_agent.data.nifty50 import (
    FALLBACK_SYMBOLS,
    NSE_NIFTY50_CSV_URL,
    NiftyConstituent,
    load_constituents_from_nse,
)


def load_nifty50_constituents(use_live_constituents: bool = True) -> list[NiftyConstituent]:
    if not use_live_constituents:
        return list(FALLBACK_SYMBOLS)
    try:
        constituents = load_constituents_from_nse()
    except Exception:
        return list(FALLBACK_SYMBOLS)
    return constituents or list(FALLBACK_SYMBOLS)


def generate_nifty50_report(
    output_dir: Path,
    period: str = "1y",
    interval: str = "1d",
    use_live_constituents: bool = True,
    file_extension: str = "md",
    fixed_filename: str | None = None,
) -> tuple[Path, dict[str, object]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    settings = get_settings()
    agent = InsightAgent(
        summary_agent=SummaryAgent(
            api_key=settings.openai_api_key,
            groq_api_key=settings.groq_api_key,
            provider=settings.ai_summary_provider,
            model=settings.ai_summary_model,
            timeout_seconds=settings.ai_summary_timeout_seconds,
        )
    )
    constituents = load_nifty50_constituents(use_live_constituents=use_live_constituents)

    analyses: list[dict[str, object]] = []
    stock_frames: dict[str, pd.DataFrame] = {}
    failures: dict[str, str] = {}

    for constituent in constituents:
        ticker = constituent.yahoo_ticker
        try:
            frame = fetch_yfinance_history(ticker=ticker, period=period, interval=interval)
            stock_frames[ticker] = frame
            analysis = agent.analyze(
                ticker=ticker,
                data=frame,
                company_name=constituent.company_name,
                industry=constituent.industry,
            )
            analysis["company_name"] = constituent.company_name
            analysis["industry"] = constituent.industry
            analyses.append(analysis)
        except AgentError as exc:
            failures[ticker] = str(exc)
        except Exception as exc:
            failures[ticker] = f"{type(exc).__name__}: {exc}"

    rankings = rank_stocks(stock_frames) if stock_frames else []
    report = _render_report(
        analyses=analyses,
        rankings=rankings,
        failures=failures,
        period=period,
        interval=interval,
        constituent_source=NSE_NIFTY50_CSV_URL if use_live_constituents else "static fallback",
    )

    if fixed_filename:
        path = output_dir / fixed_filename
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        normalized_extension = file_extension.lower().lstrip(".")
        path = output_dir / f"nifty50_insight_report_{timestamp}.{normalized_extension}"
    path.write_text(report, encoding="utf-8")
    return path, {"analyses": analyses, "rankings": rankings, "failures": failures}


def _render_report(
    analyses: list[dict[str, object]],
    rankings: list[dict[str, object]],
    failures: dict[str, str],
    period: str,
    interval: str,
    constituent_source: str,
) -> str:
    generated_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    pattern_counter = Counter(
        pattern["direction"]
        for analysis in analyses
        for pattern in analysis.get("patterns", [])
        if isinstance(pattern, dict)
    )

    source_label = "NSE live" if "nseindia" in constituent_source else constituent_source
    lines = [
        "# NIFTY 50 AI Insight Report",
        "",
        f"**Generated:** {generated_at}  |  **Window:** {period} {interval}  "
        f"|  **Source:** {source_label}  |  **Stocks:** {len(analyses)}  "
        + (f"|  **Failures:** {len(failures)}" if failures else ""),
        "",
        "*Informational analysis only — not investment advice.*",
        "",
        "## Market Snapshot",
        "",
        f"- Bullish signals detected: {pattern_counter.get('bullish', 0)}",
        f"- Bearish signals detected: {pattern_counter.get('bearish', 0)}",
        "",
    ]

    if rankings:
        lines.extend(["## Top 10 Stocks", ""])
        lines.append("| # | Ticker | 1Y Return | Volatility | Risk-Adj Score |")
        lines.append("| --- | --- | --- | --- | --- |")
        for row in rankings[:10]:
            ret = row["one_year_return_pct"]
            arrow = "▲" if isinstance(ret, float) and ret > 0 else "▼"
            lines.append(
                f"| {row['rank']} | {row['ticker']} | {arrow} {ret}% "
                f"| {row['annualized_volatility_pct']}% | {row['risk_adjusted_score']} |"
            )
        lines.append("")

        lines.extend(["## Bottom 10 Stocks", ""])
        lines.append("| # | Ticker | 1Y Return | Volatility | Risk-Adj Score |")
        lines.append("| --- | --- | --- | --- | --- |")
        for row in rankings[-10:]:
            ret = row["one_year_return_pct"]
            arrow = "▲" if isinstance(ret, float) and ret > 0 else "▼"
            lines.append(
                f"| {row['rank']} | {row['ticker']} | {arrow} {ret}% "
                f"| {row['annualized_volatility_pct']}% | {row['risk_adjusted_score']} |"
            )
        lines.append("")

    lines.extend(["## Stock Summaries", ""])
    for analysis in sorted(analyses, key=lambda item: str(item["ticker"])):
        metrics = analysis["metrics"]
        patterns = analysis["patterns"]
        pattern_names = ", ".join(
            p["name"].replace("_", " ").title() for p in patterns[:5]
        ) or "None"
        ret = metrics["one_year_return_pct"]
        ret_arrow = "▲" if isinstance(ret, float) and ret > 0 else "▼"
        lines.extend(
            [
                f"### {analysis['ticker']} — {analysis['company_name']}",
                "",
                str(analysis["summary"]),
                "",
                (
                    f"| Industry | Close | 1Y Return | Volatility | RSI 14 |\n"
                    f"| --- | --- | --- | --- | --- |\n"
                    f"| {analysis['industry']} "
                    f"| ₹{metrics['latest_close']:,.2f} "
                    f"| {ret_arrow} {ret}% "
                    f"| {metrics['annualized_volatility_pct']}% "
                    f"| {metrics['rsi_14']} |"
                ),
                "",
                f"**Signals:** {pattern_names}",
                "",
            ]
        )

    if failures:
        lines.extend(["## Fetch Failures", ""])
        for ticker, reason in failures.items():
            lines.append(f"- {ticker}: {reason}")
        lines.append("")

    return "\n".join(lines)
