from app.core.config import get_settings
from app.services.ai.base import AIProvider
from app.services.ai.gemini import GeminiAIProvider
from app.services.ai.mock import MockAIProvider

_PROVIDERS: dict[str, type[AIProvider]] = {
    "mock": MockAIProvider,
    "gemini": GeminiAIProvider,
}


def get_ai_provider(provider_name: str | None = None) -> AIProvider:
    """Instantiate the configured AI provider adapter."""
    selected = (
        provider_name if provider_name is not None else get_settings().ai_provider
    ).strip().lower()

    provider_cls = _PROVIDERS.get(selected)
    if provider_cls is None:
        supported = ", ".join(sorted(_PROVIDERS))
        raise ValueError(f"Unsupported AI provider '{selected}'. Expected one of: {supported}.")

    return provider_cls()
