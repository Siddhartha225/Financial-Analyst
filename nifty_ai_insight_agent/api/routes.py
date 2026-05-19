from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from nifty_ai_insight_agent.agents.insight_agent import InsightAgent
from nifty_ai_insight_agent.agents.summary_agent import SummaryAgent
from nifty_ai_insight_agent.analysis.rankings import rank_stocks
from nifty_ai_insight_agent.api.schemas import (
    AnalysisResponse,
    AnalyzeRequest,
    HealthResponse,
    RankingRequest,
    RankingResponse,
)
from nifty_ai_insight_agent.core.config import Settings, get_settings
from nifty_ai_insight_agent.core.errors import DataValidationError, MarketDataError
from nifty_ai_insight_agent.data.loader import fetch_yfinance_history, load_csv_bytes
from nifty_ai_insight_agent.data.validators import records_to_dataframe

router = APIRouter()


def get_insight_agent(settings: Settings = Depends(get_settings)) -> InsightAgent:
    return InsightAgent(
        summary_agent=SummaryAgent(
            api_key=settings.openai_api_key,
            groq_api_key=settings.groq_api_key,
            provider=settings.ai_summary_provider,
            model=settings.ai_summary_model,
            timeout_seconds=settings.ai_summary_timeout_seconds,
        )
    )


@router.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name)


@router.post("/analyze", response_model=AnalysisResponse)
def analyze_records(
    request: AnalyzeRequest,
    agent: InsightAgent = Depends(get_insight_agent),
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    try:
        data = records_to_dataframe(
            [record.model_dump() for record in request.records],
            minimum_records=settings.minimum_records,
        )
        return agent.analyze(request.ticker, data)
    except DataValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/analyze/upload", response_model=AnalysisResponse)
async def analyze_upload(
    ticker: str,
    file: UploadFile = File(...),
    agent: InsightAgent = Depends(get_insight_agent),
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV uploads are supported.")

    try:
        data = load_csv_bytes(await file.read(), minimum_records=settings.minimum_records)
        return agent.analyze(ticker, data)
    except DataValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/analyze/live/{ticker}", response_model=AnalysisResponse)
def analyze_live(
    ticker: str,
    agent: InsightAgent = Depends(get_insight_agent),
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    try:
        data = fetch_yfinance_history(
            ticker=ticker,
            period=settings.default_period,
            interval=settings.default_interval,
            minimum_records=settings.minimum_records,
        )
        return agent.analyze(ticker, data)
    except DataValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except MarketDataError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/rankings", response_model=RankingResponse)
def rankings(
    request: RankingRequest,
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    try:
        frames = {
            ticker: records_to_dataframe(
                [record.model_dump() for record in records],
                minimum_records=settings.minimum_records,
            )
            for ticker, records in request.stocks.items()
        }
    except DataValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {"rankings": rank_stocks(frames)}


@router.post("/patterns", response_model=AnalysisResponse)
def patterns(
    request: AnalyzeRequest,
    agent: InsightAgent = Depends(get_insight_agent),
    settings: Settings = Depends(get_settings),
) -> dict[str, object]:
    return analyze_records(request=request, agent=agent, settings=settings)
