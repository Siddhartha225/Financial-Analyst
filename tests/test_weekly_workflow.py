from __future__ import annotations

from pathlib import Path

from nifty_ai_insight_agent.workflows import weekly


def test_weekly_workflow_writes_latest_report_and_metadata(
    tmp_path: Path,
    monkeypatch,
) -> None:
    latest_report = tmp_path / "latest_nifty50_insight_report.txt"

    def fake_generate_nifty50_report(**kwargs):
        assert kwargs["output_dir"] == tmp_path
        assert kwargs["period"] == "6mo"
        assert kwargs["interval"] == "1d"
        assert kwargs["file_extension"] == "txt"
        assert kwargs["fixed_filename"] == "latest_nifty50_insight_report.txt"
        latest_report.write_text("weekly report", encoding="utf-8")
        return latest_report, {
            "analyses": [{"ticker": "RELIANCE.NS"}, {"ticker": "TCS.NS"}],
            "failures": {"BAD.NS": "No market data returned."},
        }

    monkeypatch.setattr(weekly, "generate_nifty50_report", fake_generate_nifty50_report)

    metadata = weekly.run_weekly_nifty_workflow(
        output_dir=tmp_path,
        period="6mo",
        interval="1d",
    )

    assert latest_report.read_text(encoding="utf-8") == "weekly report"
    assert (tmp_path / "latest_run.json").exists()
    assert metadata["report_path"] == str(latest_report)
    assert metadata["stocks_analyzed"] == 2
    assert metadata["fetch_failures"] == 1
    assert metadata["failed_tickers"] == ["BAD.NS"]
