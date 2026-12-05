import re
from pathlib import Path
from typing import Literal

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from classroom.providers.contracts import ModelIdentifier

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
    gemini_model: ModelIdentifier = "gemini-3.5-flash-lite"
    llm_provider: Literal["gemini"] = "gemini"
    llm_timeout_seconds: float = Field(default=30, gt=0, le=120)
    llm_max_retries: int = Field(default=2, ge=0, le=5)
    llm_retry_backoff_seconds: float = Field(default=0.25, ge=0.01, le=10)
    llm_temperature: float = Field(default=0.3, ge=0, le=2)
    llm_max_output_tokens: int = Field(default=512, ge=1, le=65536)
    llm_max_concurrency: int = Field(default=4, ge=1, le=64)
    supabase_url: AnyHttpUrl | None = None
    supabase_jwt_issuer: AnyHttpUrl | None = None
    supabase_jwks_url: AnyHttpUrl | None = None
    supabase_jwt_audience: str = Field(default="authenticated", min_length=1, max_length=128)
    supabase_jwt_algorithms: tuple[Literal["ES256", "RS256"], ...] = Field(
        default=("ES256", "RS256"), min_length=1, max_length=2
    )
    supabase_auth_timeout_seconds: float = Field(default=3, gt=0, le=10)
    supabase_jwks_ttl_seconds: int = Field(default=300, ge=10, le=600)
    worker_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9._-]{1,64}$")
    worker_poll_seconds: float = Field(default=1, ge=0.1, le=30)
    worker_lease_seconds: float = Field(default=60, ge=3, le=600)
    worker_heartbeat_seconds: float = Field(default=10, ge=0.25, le=120)
    worker_max_attempts: int = Field(default=5, ge=1, le=20)
    worker_owner_queue_limit: int = Field(default=20, ge=1, le=1000)
    worker_retry_base_seconds: float = Field(default=2, ge=0.1, le=120)
    worker_retry_max_seconds: float = Field(default=60, ge=0.1, le=900)
    worker_concurrency: int = Field(default=1, ge=1, le=8)
    worker_shutdown_seconds: float = Field(default=20, ge=0.1, le=300)
    worker_checkpoint_file: Path | None = None
    worker_checkpoint_dsn: SecretStr | None = None
    classroom_signing_key: SecretStr | None = None
    study_conversation_retention_days: int = Field(default=0, ge=0, le=3650)
    study_note_retention_days: int = Field(default=0, ge=0, le=3650)
    study_pending_generation_retention_hours: int = Field(default=0, ge=0, le=720)
    study_document_retention_days: int = Field(default=0, ge=0, le=3650)
    study_owner_max_documents: int = Field(default=20, ge=1, le=20)
    study_owner_max_bytes: int = Field(default=40 * 1024 * 1024, ge=1, le=40 * 1024 * 1024)
    study_owner_max_upload_receipts: int = Field(default=200, ge=1, le=200)
    study_owner_max_generation_receipts: int = Field(default=200, ge=1, le=200)
    classroom_command_limit: int = Field(default=30, ge=1, le=120)

    @field_validator("classroom_signing_key", mode="before")
    @classmethod
    def validate_classroom_signing_key(cls, value: object) -> object:
        if isinstance(value, SecretStr):
            value = value.get_secret_value()
        if isinstance(value, str) and not value.strip():
            return None
        if value is not None and (
            not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", value)
        ):
            raise ValueError("Use a 32-byte hexadecimal classroom signing key")
        return value

    @model_validator(mode="after")
    def validate_worker_timing(self):
        if self.worker_heartbeat_seconds * 3 > self.worker_lease_seconds:
            raise ValueError("The lease must allow at least three heartbeat intervals")
        if self.worker_retry_base_seconds > self.worker_retry_max_seconds:
            raise ValueError("The retry maximum must be at least the base delay")
        return self

    @property
    def auth_issuer(self) -> str:
        return f"{str(self.supabase_url).rstrip('/')}/auth/v1"

    @property
    def auth_jwks_url(self) -> str:
        return f"{self.auth_issuer}/.well-known/jwks.json"

    @model_validator(mode="after")
    def validate_auth_origin(self):
        origin = self.supabase_url
        if origin is None:
            if self.supabase_jwt_issuer or self.supabase_jwks_url:
                raise ValueError("SUPABASE_URL is required with explicit Auth URLs")
            return self
        if (
            origin.scheme != "https"
            or origin.path not in ("/", None)
            or any((origin.username, origin.password, origin.query, origin.fragment))
            or (self.supabase_jwt_issuer and str(self.supabase_jwt_issuer) != self.auth_issuer)
            or (self.supabase_jwks_url and str(self.supabase_jwks_url) != self.auth_jwks_url)
        ):
            raise ValueError("Configure the HTTPS Supabase origin and its matching Auth URLs")
        return self

    @field_validator(
        "gemini_api_key",
        "supabase_url",
        "supabase_jwt_issuer",
        "supabase_jwks_url",
        "worker_id",
        "worker_checkpoint_file",
        "worker_checkpoint_dsn",
        mode="before",
    )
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

    @field_validator("gemini_model", mode="before")
    @classmethod
    def strip_model_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("cors_origins")
    @classmethod
    def require_origins(cls, origins: list[AnyHttpUrl]) -> list[AnyHttpUrl]:
        for origin in origins:
            if origin.path not in ("", "/") or any(
                (origin.username, origin.password, origin.query, origin.fragment)
            ):
                raise ValueError("CORS entries must be origins without paths or credentials")
        return origins
