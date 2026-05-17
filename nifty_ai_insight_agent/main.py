from fastapi import FastAPI

from nifty_ai_insight_agent.api.routes import router
from nifty_ai_insight_agent.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        description="Analyze NIFTY 50 stock data and generate technical insights.",
        version="0.1.0",
    )
    app.include_router(router)
    return app


app = create_app()

