from __future__ import annotations

from types import SimpleNamespace

from nifty_ai_insight_agent.agents.summary_agent import SummaryAgent


METRICS = {
    "as_of": "2026-05-15",
    "latest_close": 1420.5,
    "one_year_return_pct": 18.4,
    "annualized_volatility_pct": 21.2,
    "rsi_14": 64.1,
}
PATTERNS = [
    {
        "name": "uptrend_alignment",
        "direction": "bullish",
        "strength": "medium",
        "description": "Close is above key moving averages.",
    }
]


class FakeResponses:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            output_text=(
                "Reliance Industries shows improving technical momentum based on the supplied "
                "NIFTY 50 metrics. This is informational analysis, not investment advice."
            )
        )


class FakeChatCompletions:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=(
                            "Reliance Industries has a constructive technical setup from the "
                            "supplied NIFTY 50 data. This is informational analysis, not investment advice."
                        )
                    )
                )
            ]
        )


class FakeClient:
    def __init__(self) -> None:
        self.responses = FakeResponses()
        self.chat = SimpleNamespace(completions=FakeChatCompletions())


class FailingResponses:
    def create(self, **kwargs):
        raise RuntimeError("API unavailable")


def test_summary_agent_calls_ai_client_with_company_context() -> None:
    client = FakeClient()
    agent = SummaryAgent(client=client, provider="openai", model="test-model")

    summary = agent.summarize(
        ticker="RELIANCE.NS",
        company_name="Reliance Industries Ltd.",
        industry="Oil Gas & Consumable Fuels",
        metrics=METRICS,
        patterns=PATTERNS,
    )

    assert "Reliance Industries" in summary
    assert client.responses.calls
    call = client.responses.calls[0]
    assert call["model"] == "test-model"
    assert "RELIANCE.NS" in str(call["input"])
    assert "Oil Gas & Consumable Fuels" in str(call["input"])
    assert "uptrend_alignment" in str(call["input"])
    assert "technical brief" in str(call["input"])


def test_summary_agent_uses_groq_provider_when_groq_key_is_configured() -> None:
    client = FakeClient()
    agent = SummaryAgent(client=client, groq_api_key="test-key")

    agent.summarize(
        ticker="RELIANCE.NS",
        company_name="Reliance Industries Ltd.",
        industry="Oil Gas & Consumable Fuels",
        metrics=METRICS,
        patterns=PATTERNS,
    )

    assert client.chat.completions.calls[0]["model"] == SummaryAgent.GROQ_DEFAULT_MODEL


def test_summary_agent_falls_back_when_ai_call_fails() -> None:
    agent = SummaryAgent(
        client=SimpleNamespace(responses=FailingResponses()),
        provider="openai",
        api_key="test-key",
    )

    summary = agent.summarize(
        ticker="RELIANCE.NS",
        company_name="Reliance Industries Ltd.",
        industry="Oil Gas & Consumable Fuels",
        metrics=METRICS,
        patterns=PATTERNS,
    )

    assert "Reliance Industries Ltd. (RELIANCE.NS)" in summary
    assert "Oil Gas & Consumable Fuels" in summary
    assert "informational analysis" in summary
