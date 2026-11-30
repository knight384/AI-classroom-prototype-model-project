from pathlib import Path
from typing import Literal

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

API_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=API_ROOT / ".env", extra="ignore", hide_input_in_errors=True, validate_default=True
    )

    app_env: Literal["development", "test", "staging", "production"] = "development"
    backend_port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = "sqlite+aiosqlite:///./data/classroom.db"
    cors_origins: list[AnyHttpUrl] = Field(default_factory=list)
    gemini_api_key: SecretStr | None = None
    gemini_model: str = Field(default="gemini-3.5-flash-lite", min_length=1)
    supabase_url: AnyHttpUrl | None = None
    supabase_jwt_audience: str = "authenticated"

    @field_validator("gemini_api_key", "supabase_url", mode="before")
    @classmethod
    def empty_is_none(cls, value: object) -> object:
        return None if isinstance(value, str) and not value.strip() else value

    @field_validator("database_url")
    @classmethod
    def require_async_database(cls, value: str) -> str:
        try:
            url = make_url(value)
        except (ArgumentError, ValueError):
            raise ValueError("DATABASE_URL must be a valid SQLAlchemy URL") from None
        if url.drivername not in {"sqlite+aiosqlite", "postgresql+psycopg"}:
            raise ValueError("Use sqlite+aiosqlite or postgresql+psycopg")
        return value

    @field_validator("gemini_model")
    @classmethod
    def require_model_name(cls, value: str) -> str:
        model = value.strip()
        if not model:
            raise ValueError("GEMINI_MODEL must not be empty")
        return model

    @field_validator("cors_origins")
    @classmethod
    def require_origins(cls, origins: list[AnyHttpUrl]) -> list[AnyHttpUrl]:
        for origin in origins:
            if origin.path not in ("", "/") or any(
                (origin.username, origin.password, origin.query, origin.fragment)
            ):
                raise ValueError("CORS entries must be origins without paths or credentials")
        return origins
