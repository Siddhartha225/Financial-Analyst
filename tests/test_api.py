from __future__ import annotations

from fastapi.testclient import TestClient

from nifty_ai_insight_agent.main import app

from tests.conftest import make_records


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint_returns_metrics_patterns_and_summary() -> None:
    response = client.post(
        "/analyze",
        json={"ticker": "RELIANCE.NS", "records": make_records()},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ticker"] == "RELIANCE.NS"
    assert body["metrics"]["latest_close"] == 179.0
    assert body["patterns"]
    assert "informational analysis" in body["summary"]


def test_rankings_endpoint_orders_by_risk_adjusted_score() -> None:
    response = client.post(
        "/rankings",
        json={
            "stocks": {
                "FAST.NS": make_records(step=2.0),
                "SLOW.NS": make_records(step=0.25),
            }
        },
    )

    assert response.status_code == 200
    rankings = response.json()["rankings"]
    assert rankings[0]["rank"] == 1
    assert {row["ticker"] for row in rankings} == {"FAST.NS", "SLOW.NS"}

