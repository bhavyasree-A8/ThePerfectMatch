from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response schema for API and database health verification."""

    status: Literal["ok", "degraded"]
    api: Literal["ok"]
    database: Literal["ok", "error"]
    environment: str
