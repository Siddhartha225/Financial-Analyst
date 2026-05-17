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

## Tests

```bash
pytest
```

## Notes

The summaries are deterministic and informational. They do not provide investment advice.

