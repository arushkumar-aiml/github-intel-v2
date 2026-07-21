"""
Central configuration, loaded from environment variables.
Never hardcode secrets — everything sensitive comes from .env (see .env.example).
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    APP_NAME: str = "GitHub Intel"
    ENV: str = "development"  # development | production
    SECRET_KEY: str = "change-me-in-production"  # used to sign JWTs
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database
    DATABASE_URL: str = "sqlite:///./github_intel.db"

    # GitHub
    GITHUB_TOKEN: str | None = None  # server-side token for higher rate limits (5000/hr vs 60/hr)

    # AI (Groq — used for the "AI Suggestions" feature. OpenAI-compatible API,
    # called directly via `requests`, no extra SDK dependency needed.)
    GROQ_API_KEY: str | None = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Stripe
    STRIPE_SECRET_KEY: str | None = None
    STRIPE_WEBHOOK_SECRET: str | None = None
    STRIPE_PRICE_ID_PRO: str | None = None
    STRIPE_PRICE_ID_ENTERPRISE: str | None = None
    FRONTEND_URL: str = "http://localhost:8000"

    # Rate limiting (per-tier, requests per day)
    FREE_TIER_DAILY_LIMIT: int = 20
    PRO_TIER_DAILY_LIMIT: int = 1000
    ENTERPRISE_TIER_DAILY_LIMIT: int = 100000


@lru_cache
def get_settings() -> Settings:
    return Settings()
