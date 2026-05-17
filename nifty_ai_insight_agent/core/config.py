from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    app_name: str = "NIFTY AI Insight Agent"
    default_period: str = "1y"
    default_interval: str = "1d"
    minimum_records: int = Field(default=30, ge=2)

    model_config = SettingsConfigDict(env_prefix="NIFTY_AGENT_")


@lru_cache
def get_settings() -> Settings:
    return Settings()

