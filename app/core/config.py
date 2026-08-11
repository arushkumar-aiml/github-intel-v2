"""Application configuration loaded from environment variables."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "GitHub Intel"
    ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    DATABASE_URL: str = "sqlite:///./github_intel.db"

    # GitHub token is optional, but raises the public API limit substantially.
    GITHUB_TOKEN: str | None = None

    # NVIDIA NIM is the only AI provider used by the application.
    NVIDIA_API_KEY: str | None = None
    NVIDIA_MODEL: str = "nvidia/nemotron-3-nano-30b-a3b"


@lru_cache
def get_settings() -> Settings:
    return Settings()
