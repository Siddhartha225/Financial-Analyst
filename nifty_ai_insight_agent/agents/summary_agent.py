from __future__ import annotations

import json
import os
import time
from typing import Any


class SummaryAgent:
    """Summarize technical data, using an AI model when configured."""

    GROQ_BASE_URL = "https://api.groq.com/openai/v1"
    OPENAI_DEFAULT_MODEL = "gpt-4.1-mini"
    GROQ_DEFAULT_MODEL = "llama-3.3-70b-versatile"

    def __init__(
        self,
        api_key: str | None = None,
        groq_api_key: str | None = None,
        provider: str = "auto",
        model: str | None = None,
        timeout_seconds: float = 20.0,
        client: Any | None = None,
    ) -> None:
        self._api_key = api_key
        self._groq_api_key = groq_api_key
        self._provider = provider
        self._model = model
        self._timeout_seconds = timeout_seconds
        self._client = client

    def summarize(
        self,
        ticker: str,
        metrics: dict[str, float | str | None],
        patterns: list[dict[str, str]],
        company_name: str | None = None,
        industry: str | None = None,
        market_context: dict | None = None,
    ) -> str:
        provider, api_key, _ = self._resolve_provider()
        if self._client is not None or (provider and api_key):
            ai_summary = self._summarize_with_ai(
                ticker=ticker,
                metrics=metrics,
                patterns=patterns,
                company_name=company_name,
                industry=industry,
                market_context=market_context,
            )
            if ai_summary:
                return ai_summary

        return self._summarize_deterministically(
            ticker=ticker,
            metrics=metrics,
            patterns=patterns,
            company_name=company_name,
            industry=industry,
        )

    def _summarize_with_ai(
        self,
        ticker: str,
        metrics: dict[str, float | str | None],
        patterns: list[dict[str, str]],
        company_name: str | None,
        industry: str | None,
        market_context: dict | None = None,
    ) -> str | None:
        client = self._client
        provider, api_key, model = self._resolve_provider()
        if not provider or not model:
            return None

        if client is None:
            try:
                from openai import OpenAI
            except ImportError:
                return None
            if provider == "groq":
                client = OpenAI(
                    api_key=api_key,
                    base_url=self.GROQ_BASE_URL,
                    timeout=self._timeout_seconds,
                )
            else:
                client = OpenAI(api_key=api_key, timeout=self._timeout_seconds)

        context_keys = (
            "rsi_14", "macd", "macd_signal", "sma_20", "sma_50",
            "one_year_return_pct", "annualized_volatility_pct",
            "drawdown_from_52w_high_pct", "volume_vs_20d_avg_pct",
            "high_52w", "low_52w", "latest_close",
        )
        payload = {
            "ticker": ticker,
            "company_name": company_name,
            "industry": industry,
            "metrics": {k: metrics[k] for k in context_keys if k in metrics},
            "patterns": [{"name": p["name"], "direction": p["direction"]} for p in patterns],
            "market_context": market_context,
        }

        messages = self._build_messages(payload)
        text = None
        for attempt in range(3):
            try:
                if provider == "groq":
                    response = client.chat.completions.create(
                        model=model,
                        messages=messages,
                        max_tokens=300,
                        temperature=0.2,
                    )
                    text = response.choices[0].message.content
                else:
                    response = client.responses.create(
                        model=model,
                        input=messages,
                        max_output_tokens=300,
                    )
                    text = getattr(response, "output_text", None)
                break
            except Exception as exc:
                # retry on rate limit with exponential backoff; give up on other errors
                if "429" in str(exc) or "rate_limit" in str(exc).lower():
                    if attempt < 2:
                        time.sleep(2 ** attempt * 5)
                        continue
                return None

        if isinstance(text, str) and text.strip():
            return text.strip()
        return None

    def _build_messages(self, payload: dict[str, object]) -> list[dict[str, str]]:
        return [
            {
                "role": "system",
                "content": (
                    "You are a concise technical analyst writing daily stock briefs for "
                    "experienced Indian equity traders. Rules:\n"
                    "- Use abbreviations freely: RSI, MACD, SMA, EMA, BB — never explain them\n"
                    "- Do NOT repeat raw metric values — interpret them (e.g. say 'overbought' not 'RSI at 71.2')\n"
                    "- Do NOT include a disclaimer — it is already in the report header\n"
                    "- 3 sentences only:\n"
                    "  1. Overall trend bias and key signal confluence\n"
                    "  2. One notable risk or divergence to watch\n"
                    "  3. What would confirm or invalidate the current setup\n"
                    "- Be specific: name the signal, the level, or the condition — not generic phrases\n"
                    "- If volume is elevated, mention it; if the stock is near a 52w high/low, mention it\n"
                    "- If market_context is provided, use it: reference the stock's rank out of total, "
                    "compare its return to the sector average, and note if the sector is broadly "
                    "bullish or bearish — this makes the commentary comparative, not just isolated"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Write a 3-sentence technical brief for this NIFTY 50 stock:\n"
                    f"{json.dumps(payload, sort_keys=True)}"
                ),
            },
        ]

    def _resolve_provider(self) -> tuple[str | None, str | None, str | None]:
        groq_api_key = self._groq_api_key or os.getenv("NIFTY_AGENT_GROQ_API_KEY")
        openai_api_key = self._api_key or os.getenv("NIFTY_AGENT_OPENAI_API_KEY")
        provider = self._provider.lower().strip()

        if provider == "auto":
            if groq_api_key:
                provider = "groq"
            elif openai_api_key:
                provider = "openai"
            else:
                return None, None, None

        if provider in {"local", "none", "off", "disabled"}:
            return None, None, None
        if provider == "groq":
            return provider, groq_api_key, self._model or self.GROQ_DEFAULT_MODEL
        if provider == "openai":
            return provider, openai_api_key, self._model or self.OPENAI_DEFAULT_MODEL
        return None, None, None

    def _summarize_deterministically(
        self,
        ticker: str,
        metrics: dict[str, float | str | None],
        patterns: list[dict[str, str]],
        company_name: str | None,
        industry: str | None,
    ) -> str:
        close = metrics.get("latest_close")
        return_pct = metrics.get("one_year_return_pct")
        volatility = metrics.get("annualized_volatility_pct")
        rsi = metrics.get("rsi_14")
        stock_label = f"{company_name} ({ticker})" if company_name else ticker
        industry_text = f" in the {industry} industry" if industry else ""

        direction = "flat"
        if isinstance(return_pct, float) and return_pct > 5:
            direction = "positive"
        elif isinstance(return_pct, float) and return_pct < -5:
            direction = "negative"

        pattern_text = self._pattern_phrase(patterns)
        return (
            f"{stock_label}{industry_text} shows a {direction} 1-year profile with latest close at {close}, "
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
