from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.database import get_db


def test_health_returns_ok_when_database_is_reachable(client: TestClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload == {
        "status": "ok",
        "api": "ok",
        "database": "ok",
        "environment": "test",
    }
    serialized = response.text.lower()
    assert "database_url" not in serialized
    assert "gemini_api_key" not in serialized
    assert "sqlite" not in serialized


def test_health_returns_503_when_database_fails(client: TestClient) -> None:
    class FailingSession:
        def execute(self, *_args, **_kwargs):
            raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    def override_failing_db():
        yield FailingSession()

    client.app.dependency_overrides[get_db] = override_failing_db

    response = client.get("/api/health")

    assert response.status_code == 503
    payload = response.json()
    assert payload == {
        "status": "degraded",
        "api": "ok",
        "database": "error",
        "environment": "test",
    }
    assert "connection refused" not in response.text.lower()
