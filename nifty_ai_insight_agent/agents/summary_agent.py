from __future__ import annotations

import json
import os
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
    ) -> str:
        provider, api_key, _ = self._resolve_provider()
        if self._client is not None or (provider and api_key):
            ai_summary = self._summarize_with_ai(
                ticker=ticker,
                metrics=metrics,
                patterns=patterns,
                company_name=company_name,
                industry=industry,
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

        payload = {
            "ticker": ticker,
            "company_name": company_name,
            "industry": industry,
            "metrics": metrics,
            "patterns": patterns,
        }

        try:
            messages = self._build_messages(payload)
            if provider == "groq":
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    max_tokens=220,
                    temperature=0.2,
                )
                text = response.choices[0].message.content
            else:
                response = client.responses.create(
                    model=model,
                    input=messages,
                    max_output_tokens=220,
                )
                text = getattr(response, "output_text", None)
        except Exception:
            return None

        if isinstance(text, str) and text.strip():
            return text.strip()
        return None

    def _build_messages(self, payload: dict[str, object]) -> list[dict[str, str]]:
        return [
            {
                "role": "system",
                "content": (
                    "You are a financial analyst assistant summarizing NIFTY 50 technical "
                    "analysis. Use only the supplied metrics and pattern signals. Be concise, "
                    "balanced, and factual. Do not invent fundamental data, prices, news, "
                    "targets, or recommendations. Add brief analyst commentary on the setup, "
                    "the main risk to watch, and what would improve or weaken the technical "
                    "view. End with: This is informational analysis, not investment advice."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Write a 4-5 sentence plain-English summary for this NIFTY 50 stock "
                    "analysis. Include one sentence of additional commentary that names the "
                    "most important watch point for the next few sessions. Keep it factual and "
                    f"non-advisory:\n{json.dumps(payload, sort_keys=True)}"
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
