from typing import Any


class MockAIProvider:
    """Deterministic mock AI provider for offline development and automated tests."""

    provider_name = "mock"

    def generate_structured(self, task: str, content: str) -> dict[str, Any]:
        """Return a predictable mock response without calling any external service."""
        return {
            "provider": self.provider_name,
            "task": task,
            "status": "mocked",
            "input_length": len(content),
        }
