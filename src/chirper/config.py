from __future__ import annotations

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # App
    app_env: str = "development"
    app_debug: bool = False
    app_title: str = "Chirper API"
    app_version: str = "1.0.0"

    # Database
    database_url: str = (
        "postgresql+asyncpg://chirper:chirper_pass@localhost:5432/chirper_db"
    )

    # JWT
    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # CORS
    cors_origins: list[str] = ["http://localhost:3000"]

    # Cache
    cache_enabled: bool = True
    cache_ttl_seconds: int = 300  # 5 minutes
    redis_url: str = "redis://localhost:6379/0"
    redis_enabled: bool = False  # Requires Redis running; set to True to enable

    @field_validator("database_url")
    @classmethod
    def validate_db_url(cls, v: str) -> str:
        if not v.startswith("postgresql"):
            msg = "DATABASE_URL must be a PostgreSQL URL"
            raise ValueError(msg)
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()
