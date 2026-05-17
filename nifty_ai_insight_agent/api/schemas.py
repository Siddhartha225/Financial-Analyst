from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class StockRecord(BaseModel):
    date: date
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: float = Field(ge=0)


class AnalyzeRequest(BaseModel):
    ticker: str = Field(min_length=1, examples=["RELIANCE.NS"])
    records: list[StockRecord]


class PatternResponse(BaseModel):
    name: str
    direction: Literal["bullish", "bearish"]
    strength: Literal["low", "medium", "high"]
    description: str


class MetadataResponse(BaseModel):
    records: int
    start_date: date
    end_date: date


class AnalysisResponse(BaseModel):
    ticker: str
    metrics: dict[str, float | str | None]
    patterns: list[PatternResponse]
    summary: str
    metadata: MetadataResponse


class RankingRequest(BaseModel):
    stocks: dict[str, list[StockRecord]] = Field(
        description="Map of ticker to OHLCV records.",
        examples={
            "RELIANCE.NS": [
                {
                    "date": "2025-05-17",
                    "open": 100,
                    "high": 103,
                    "low": 99,
                    "close": 102,
                    "volume": 1000000,
                }
            ]
        },
    )


class RankingRow(BaseModel):
    ticker: str
    rank: int
    one_year_return_pct: float | None
    annualized_volatility_pct: float | None
    rsi_14: float | None
    risk_adjusted_score: float | None


class RankingResponse(BaseModel):
    rankings: list[RankingRow]


class HealthResponse(BaseModel):
    status: str
    service: str

