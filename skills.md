# NIFTY AI Insight Agent Skills

## Project

NIFTY AI Insight Agent

## Agent Purpose

Build an AI agent that generates insights from NIFTY 50 stock data for the last 1 year.

## Goals

- Analyze NIFTY 50 data.
- Generate AI summaries from market, sector, and stock-level signals.
- Detect technical patterns in historical price and volume data.
- Expose analysis and insight generation through FastAPI APIs.

## Core Capabilities

- Fetch or ingest 1 year of NIFTY 50 stock data.
- Clean, normalize, and validate market data using pandas.
- Calculate technical indicators such as moving averages, RSI, MACD, Bollinger Bands, volatility, returns, and volume trends.
- Detect technical patterns such as trend reversals, breakouts, support and resistance zones, momentum shifts, and moving-average crossovers.
- Rank stocks by performance, volatility, momentum, and risk-adjusted return.
- Generate concise AI summaries for individual stocks and the broader NIFTY 50 index.
- Provide structured API responses suitable for dashboards, reports, and downstream agents.

## API Expectations

- Use FastAPI for all HTTP APIs.
- Provide endpoints for stock-level analysis, index-level summaries, technical pattern detection, and health checks.
- Validate request and response payloads with typed schemas.
- Return JSON responses with clear fields for metrics, detected patterns, summaries, and metadata.

## Coding Standards

- Use modular code with separate layers for data access, analysis, agent logic, API routes, and schemas.
- Use Python type hints throughout the codebase.
- Use pandas for data processing and analysis.
- Keep agents stateless; store no conversation or request-specific state inside agent instances.
- Keep functions small, testable, and focused on one responsibility.
- Prefer explicit error handling for missing data, invalid tickers, API failures, and insufficient historical records.
- Use configuration values for external data sources, model settings, and API behavior.
- Write tests for indicators, pattern detection, summaries, and API responses.

## Suggested Module Structure

```text
nifty_ai_insight_agent/
  api/
    routes.py
    schemas.py
  agents/
    insight_agent.py
    summary_agent.py
  analysis/
    indicators.py
    patterns.py
    rankings.py
  data/
    loader.py
    validators.py
  core/
    config.py
    errors.py
  main.py
tests/
  test_indicators.py
  test_patterns.py
  test_api.py
```

## Agent Constraints

- The agent must operate only on the input data and configuration provided for each request.
- The agent must not persist user requests, generated summaries, or intermediate analysis in memory between calls.
- The agent must return deterministic numeric analysis for the same input data.
- AI-generated text should be grounded in calculated metrics and detected patterns.

## Output Style

- Summaries should be concise, factual, and decision-support oriented.
- Insights should separate observed data from model-generated interpretation.
- Include confidence or signal strength where useful.
- Avoid investment advice language; present analysis as informational.
