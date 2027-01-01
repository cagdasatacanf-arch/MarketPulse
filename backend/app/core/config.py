from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "MarketPulse"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://marketpulse:marketpulse@localhost:5432/marketpulse"
    DATABASE_URL_SYNC: str = "postgresql://marketpulse:marketpulse@localhost:5432/marketpulse"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Feed fetching
    FEED_FETCH_INTERVAL_MINUTES: int = 15
    FEED_FETCH_TIMEOUT_SECONDS: int = 30
    MAX_ARTICLES_PER_FEED: int = 50

    # Gemini API (optional, for Phase 3)
    GEMINI_API_KEY: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
