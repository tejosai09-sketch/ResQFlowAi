"""Application configuration settings loaded from environment variables."""

import os
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

_ROOT_ENV = Path(__file__).resolve().parent.parent.parent / ".env"
if _ROOT_ENV.exists():
    load_dotenv(_ROOT_ENV, override=False)


class Settings(BaseModel):
    app_name: str = "ResQFlow AI"
    app_env: str = os.getenv("APP_ENV", "development")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/resqflow.db")
    cors_origins: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]
    secret_key: str = os.getenv(
        "AUTH_SECRET_KEY", "resqflow-dev-only-change-in-production-key"
    )
    access_token_expire_minutes: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480")
    )
    open_meteo_base_url: str = os.getenv(
        "OPEN_METEO_BASE_URL", "https://api.open-meteo.com/v1"
    )
    osrm_base_url: str = os.getenv(
        "OSRM_BASE_URL", "https://router.project-osrm.org"
    )
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    agent_timeout_seconds: float = float(os.getenv("AGENT_TIMEOUT_SECONDS", "12"))
    agent_max_attempts: int = int(os.getenv("AGENT_MAX_ATTEMPTS", "2"))
    external_http_timeout_seconds: float = float(
        os.getenv("EXTERNAL_HTTP_TIMEOUT_SECONDS", "4")
    )
    external_cache_ttl_seconds: int = int(os.getenv("EXTERNAL_CACHE_TTL_SECONDS", "600"))


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.app_env.lower() == "production":
        if settings.secret_key == "resqflow-dev-only-change-in-production-key" or len(settings.secret_key) < 32:
            raise ValueError("Production requires AUTH_SECRET_KEY with at least 32 characters")
        if settings.database_url.startswith("sqlite:"):
            raise ValueError("Production requires a persistent database; SQLite is local-demo only")
    return settings
