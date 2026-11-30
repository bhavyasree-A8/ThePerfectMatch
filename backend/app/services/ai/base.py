from typing import Any, Protocol


class AIProvider(Protocol):
    """Interface that all AI provider adapters must satisfy."""

    provider_name: str

    def generate_structured(self, task: str, content: str) -> dict[str, Any]:
        """Run a structured extraction or generation task and return JSON-compatible data."""
        ...
