from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    app_name: str = "NIFTY AI Insight Agent"
    default_period: str = "1y"
    default_interval: str = "1d"
    minimum_records: int = Field(default=30, ge=2)
    openai_api_key: str | None = None
    groq_api_key: str | None = None
    ai_summary_provider: str = "auto"
    ai_summary_model: str | None = None
    ai_summary_timeout_seconds: float = Field(default=20.0, gt=0)

    brevo_api_key: str | None = None
    email_sender: str | None = None
    email_sender_name: str = "NIFTY AI Insight Agent"
    email_recipient: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_prefix="NIFTY_AGENT_")


@lru_cache
def get_settings() -> Settings:
    return Settings()
