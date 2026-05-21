from __future__ import annotations

import json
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
from nifty_ai_insight_agent.reporting.html_renderer import render_report_pdf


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
    constituent_map: dict[str, NiftyConstituent] = {c.yahoo_ticker: c for c in constituents}

    analyses: list[dict[str, object]] = []
    stock_frames: dict[str, pd.DataFrame] = {}
    failures: dict[str, str] = {}

    # Phase 1 — fetch all frames so rankings can be computed before any AI call
    for constituent in constituents:
        ticker = constituent.yahoo_ticker
        try:
            stock_frames[ticker] = fetch_yfinance_history(
                ticker=ticker, period=period, interval=interval
            )
        except Exception as exc:
            failures[ticker] = f"{type(exc).__name__}: {exc}"

    # Phase 2 — rank all stocks and build per-stock market context
    rankings = rank_stocks(stock_frames) if stock_frames else []
    rank_by_ticker = {row["ticker"]: row for row in rankings}

    # Phase 3 — analyze each stock with full market context injected
    for ticker, frame in stock_frames.items():
        constituent = constituent_map[ticker]
        try:
            market_context = _build_market_context(
                ticker=ticker,
                industry=constituent.industry,
                rankings=rankings,
                rank_by_ticker=rank_by_ticker,
                constituent_map=constituent_map,
            )
            analysis = agent.analyze(
                ticker=ticker,
                data=frame,
                company_name=constituent.company_name,
                industry=constituent.industry,
                market_context=market_context,
            )
            analysis["company_name"] = constituent.company_name
            analysis["industry"] = constituent.industry
            analyses.append(analysis)
        except AgentError as exc:
            failures[ticker] = str(exc)
        except Exception as exc:
            failures[ticker] = f"{type(exc).__name__}: {exc}"
    pattern_counter = Counter(
        p["direction"]
        for a in analyses
        for p in a.get("patterns", [])
        if isinstance(p, dict)
    )
    constituent_source = NSE_NIFTY50_CSV_URL if use_live_constituents else "static fallback"
    source_label = "NSE live" if "nseindia" in constituent_source else constituent_source

    report_data = {
        "generated_at": datetime.now().astimezone().isoformat(),
        "period": period,
        "interval": interval,
        "constituent_source": source_label,
        "stocks_analyzed": len(analyses),
        "fetch_failures": len(failures),
        "failed_tickers": list(failures.keys()),
        "market_snapshot": {
            "bullish_signals": pattern_counter.get("bullish", 0),
            "bearish_signals": pattern_counter.get("bearish", 0),
        },
        "rankings": rankings,
        "analyses": analyses,
        "failures": failures,
    }

    json_path = output_dir / "latest_report_data.json"
    json_path.write_text(json.dumps(report_data, default=str, indent=2), encoding="utf-8")

    if fixed_filename:
        pdf_path = output_dir / fixed_filename
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = output_dir / f"nifty50_insight_report_{timestamp}.pdf"

    html_path = pdf_path.with_suffix(".html")
    render_report_pdf(report_data, pdf_path, html_path)
    return pdf_path, {"analyses": analyses, "rankings": rankings, "failures": failures}


def _build_market_context(
    ticker: str,
    industry: str,
    rankings: list[dict[str, object]],
    rank_by_ticker: dict[str, dict[str, object]],
    constituent_map: dict[str, NiftyConstituent],
) -> dict[str, object]:
    returns = [r["one_year_return_pct"] for r in rankings if isinstance(r["one_year_return_pct"], float)]
    positive_count = sum(1 for r in returns if r > 0)
    market_avg = round(sum(returns) / len(returns), 2) if returns else None

    sector_returns = [
        r["one_year_return_pct"]
        for r in rankings
        if isinstance(r["one_year_return_pct"], float)
        and constituent_map.get(str(r["ticker"]), NiftyConstituent("", "", "")).industry == industry
    ]
    sector_avg = round(sum(sector_returns) / len(sector_returns), 2) if sector_returns else None

    row = rank_by_ticker.get(ticker, {})
    return {
        "stock_rank": row.get("rank"),
        "total_stocks": len(rankings),
        "positive_return_count": positive_count,
        "negative_return_count": len(returns) - positive_count,
        "market_avg_return_pct": market_avg,
        "sector": industry,
        "sector_stock_count": len(sector_returns),
        "sector_avg_return_pct": sector_avg,
        "top_3_tickers": [r["ticker"] for r in rankings[:3]],
        "bottom_3_tickers": [r["ticker"] for r in rankings[-3:]],
    }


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
