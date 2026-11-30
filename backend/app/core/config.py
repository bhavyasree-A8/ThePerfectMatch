from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BACKEND_DIR.parent
DEFAULT_SQLITE_PATH = BACKEND_DIR / "theperfectmatch.db"


def resolve_database_url(database_url: str) -> str:
    """Resolve relative SQLite paths against BACKEND_DIR regardless of working directory."""
    sqlite_prefix = "sqlite:///"
    if not database_url.startswith(sqlite_prefix):
        return database_url

    raw_path = database_url.removeprefix(sqlite_prefix)
    if raw_path == ":memory:" or raw_path.startswith("file:") or raw_path.startswith("/"):
        return database_url

    parsed_path = Path(raw_path)
    if parsed_path.is_absolute():
        return database_url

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
    ai_provider: str = "mock"
    gemini_api_key: SecretStr | None = None
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    @field_validator("database_url", mode="after")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        return resolve_database_url(value)


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
