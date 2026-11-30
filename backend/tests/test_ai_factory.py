from pathlib import Path

import pytest

from app.core.config import BACKEND_DIR, Settings, get_settings
from app.services.ai.factory import get_ai_provider
from app.services.ai.gemini import GeminiAIProvider
from app.services.ai.mock import MockAIProvider


def test_get_ai_provider_returns_mock_and_generates_deterministic_output() -> None:
    provider = get_ai_provider("mock")

    assert isinstance(provider, MockAIProvider)
    result = provider.generate_structured("extract_profile", "Python FastAPI")
    assert result == {
        "provider": "mock",
        "task": "extract_profile",
        "status": "mocked",
        "input_length": 14,
    }


def test_get_ai_provider_uses_settings_when_argument_omitted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    get_settings.cache_clear()
    monkeypatch.setenv("AI_PROVIDER", "mock")
    try:
        provider = get_ai_provider()
        assert isinstance(provider, MockAIProvider)
    finally:
        get_settings.cache_clear()


def test_get_ai_provider_returns_unimplemented_gemini_placeholder() -> None:
    provider = get_ai_provider("gemini")

    assert isinstance(provider, GeminiAIProvider)
    with pytest.raises(NotImplementedError, match="not implemented yet"):
        provider.generate_structured("extract_profile", "Sample resume text")


@pytest.mark.parametrize("invalid_name", ["", "openai", "anthropic", "unknown"])
def test_get_ai_provider_rejects_invalid_provider(invalid_name: str) -> None:
    with pytest.raises(ValueError, match="Unsupported AI provider"):
        get_ai_provider(invalid_name)


def test_settings_resolve_relative_sqlite_path_to_backend_dir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    settings = Settings(database_url="sqlite:///./custom.db")

    expected = f"sqlite:///{(BACKEND_DIR / 'custom.db').resolve().as_posix()}"
    assert settings.database_url == expected


def test_settings_preserve_in_memory_sqlite_and_mask_api_key() -> None:
    settings = Settings(
        database_url="sqlite:///:memory:",
        gemini_api_key="super-secret-test-key",
    )

    assert settings.database_url == "sqlite:///:memory:"
    assert "super-secret-test-key" not in repr(settings)
    assert "super-secret-test-key" not in str(settings)
