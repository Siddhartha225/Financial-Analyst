# NIFTY AI Insight Agent

A stateless FastAPI service that analyzes NIFTY 50 stock data, calculates technical
indicators, detects technical patterns, ranks stocks, and generates grounded AI-style
summaries from the metrics.

## Features

- Analyze one year of NIFTY 50 stock data from CSV uploads or optional live fetches.
- Calculate returns, volatility, RSI, MACD, Bollinger Bands, moving averages, and volume trends.
- Detect momentum, breakout, support/resistance, reversal, and moving-average crossover signals.
- Generate concise informational summaries grounded in calculated metrics.
- Expose JSON APIs through FastAPI.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

For optional live market data fetching:

```bash
pip install -r requirements-market-data.txt
```

## Run

```bash
uvicorn nifty_ai_insight_agent.main:app --reload
```

Open:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`

## CSV Format

CSV input should contain at least:

```text
date,open,high,low,close,volume
```

Optional ticker column:

```text
ticker,date,open,high,low,close,volume
```

## Example API Calls

Analyze uploaded CSV:

```bash
curl -X POST "http://127.0.0.1:8000/analyze/upload?ticker=RELIANCE.NS" \
  -F "file=@data/reliance.csv"
```

Analyze JSON records:

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "RELIANCE.NS",
    "records": [
      {"date": "2025-05-17", "open": 100, "high": 103, "low": 99, "close": 102, "volume": 1000000}
    ]
  }'
```

Fetch live data when `yfinance` is installed and network access is available:

```bash
curl "http://127.0.0.1:8000/analyze/live/RELIANCE.NS"
```

## AI Summaries

By default, summaries fall back to a deterministic local summary. To enable AI-generated
summaries, install the dependencies and provide either a Groq or OpenAI API key.

Groq is preferred automatically when a Groq key is available:

```bash
export GROQ_API_KEY="..."
# or
export NIFTY_AGENT_GROQ_API_KEY="..."
```

OpenAI is also supported:

```bash
export OPENAI_API_KEY="..."
# or
export NIFTY_AGENT_OPENAI_API_KEY="..."
```

Optional settings:

```bash
export NIFTY_AGENT_AI_SUMMARY_PROVIDER="groq"  # auto, groq, openai, or local
export NIFTY_AGENT_AI_SUMMARY_MODEL="llama-3.3-70b-versatile"
export NIFTY_AGENT_AI_SUMMARY_TIMEOUT_SECONDS="20"
```

## Tests

```bash
pytest
```

## Weekly Agentic Workflow

Run the weekly workflow manually:

```bash
.venv/bin/python scripts/run_weekly_workflow.py
```

The workflow:

- Fetches current NIFTY 50 constituents.
- Pulls 1 year of daily stock data.
- Runs the stateless insight agent for every stock.
- Writes a timestamped TXT report in `reports/`.
- Updates `reports/latest_nifty50_insight_report.txt`.
- Updates `reports/latest_run.json` with run metadata.

## Notes

The summaries are deterministic and informational. They do not provide investment advice.
