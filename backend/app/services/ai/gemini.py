from typing import Any


class GeminiAIProvider:
    """Unimplemented Milestone 1 placeholder for Google Gemini integration."""

    provider_name = "gemini"

    def generate_structured(self, task: str, content: str) -> dict[str, Any]:
        """Raise NotImplementedError until Milestone 2 adds the Gemini SDK integration."""
        raise NotImplementedError(
            "GeminiAIProvider is not implemented yet. Use AI_PROVIDER=mock for Milestone 1."
        )
