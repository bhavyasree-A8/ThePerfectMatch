import json
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BACKEND_DIR.parent
DEFAULT_SQLITE_PATH = BACKEND_DIR / "theperfectmatch.db"
DEFAULT_UPLOAD_DIR = BACKEND_DIR / "uploads"


def resolve_database_url(database_url: str) -> str:
    """Normalize PostgreSQL URLs and resolve relative SQLite paths against BACKEND_DIR."""
    cleaned = database_url.strip()
    if cleaned.startswith("postgres://"):
        return f"postgresql+psycopg://{cleaned.removeprefix('postgres://')}"
    if cleaned.startswith("postgresql://"):
        return f"postgresql+psycopg://{cleaned.removeprefix('postgresql://')}"

    sqlite_prefix = "sqlite:///"
    if not cleaned.startswith(sqlite_prefix):
        return cleaned

    raw_path = cleaned.removeprefix(sqlite_prefix)
    if raw_path == ":memory:" or raw_path.startswith("file:") or raw_path.startswith("/"):
        return cleaned

    parsed_path = Path(raw_path)
    if parsed_path.is_absolute():
        return cleaned

    resolved_path = (BACKEND_DIR / parsed_path).resolve()
    return f"{sqlite_prefix}{resolved_path.as_posix()}"


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables and optional root .env."""

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    database_url: str = f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}"
    upload_dir: Path = DEFAULT_UPLOAD_DIR
    max_upload_size_bytes: int = 5 * 1024 * 1024

    auth_mode: Literal["local_dev", "supabase"] = "local_dev"
    local_dev_user_id: str = "local-dev-user"
    supabase_url: str | None = None
    supabase_jwt_secret: SecretStr | None = None
    supabase_jwt_audience: str = "authenticated"

    storage_backend: Literal["local", "supabase"] = "local"
    supabase_service_role_key: SecretStr | None = None
    supabase_storage_bucket: str = "resumes"

    ai_provider: str = "mock"
    gemini_api_key: SecretStr | None = None
    cors_origins: Annotated[list[str], NoDecode] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return []
            if stripped.startswith("["):
                parsed = json.loads(stripped)
                if not isinstance(parsed, list):
                    raise ValueError("CORS_ORIGINS JSON value must be a list of origin strings.")
                items = [str(item) for item in parsed]
            else:
                items = stripped.split(",")
        elif isinstance(value, (list, tuple, set)):
            items = [str(item) for item in value]
        else:
            raise ValueError("CORS_ORIGINS must be a list or comma-separated string of origins.")

        cleaned: list[str] = []
        for item in items:
            origin = item.strip().rstrip("/")
            if origin and origin not in cleaned:
                cleaned.append(origin)
        return cleaned

    @field_validator("database_url", mode="after")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        return resolve_database_url(value)

    @field_validator("upload_dir", mode="after")
    @classmethod
    def _normalize_upload_dir(cls, value: Path) -> Path:
        if value.is_absolute():
            return value
        return (BACKEND_DIR / value).resolve()

    @field_validator("supabase_url", mode="before")
    @classmethod
    def _normalize_supabase_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip().rstrip("/")
        return stripped or None

    @model_validator(mode="after")
    def _validate_environment_safety(self) -> "Settings":
        env = self.app_env.strip().lower()
        if env == "production":
            if self.auth_mode != "supabase":
                raise ValueError("Production environment requires AUTH_MODE=supabase.")
            if self.storage_backend != "supabase":
                raise ValueError("Production environment requires STORAGE_BACKEND=supabase.")
            if self.database_url.startswith("sqlite"):
                raise ValueError("Production environment requires a PostgreSQL DATABASE_URL.")
            if not self.cors_origins or "*" in self.cors_origins:
                raise ValueError(
                    "Production environment requires explicit CORS_ORIGINS without '*'."
                )

        if self.auth_mode == "supabase" and not (
            self.supabase_url or self.supabase_jwt_secret
        ):
            raise ValueError(
                "AUTH_MODE=supabase requires SUPABASE_URL or SUPABASE_JWT_SECRET."
            )

        if self.storage_backend == "supabase":
            if not self.supabase_url or not self.supabase_service_role_key:
                raise ValueError(
                    "STORAGE_BACKEND=supabase requires SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY."
                )
            if not self.supabase_storage_bucket.strip():
                raise ValueError("SUPABASE_STORAGE_BUCKET must not be empty.")

        return self


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
