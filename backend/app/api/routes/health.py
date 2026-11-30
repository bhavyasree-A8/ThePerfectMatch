from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import check_database_health, get_db
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health(
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> HealthResponse | JSONResponse:
    """Report API and database health separately; return 503 if the database check fails."""
    db_healthy = check_database_health(db)
    if db_healthy:
        return HealthResponse(
            status="ok",
            api="ok",
            database="ok",
            environment=settings.app_env,
        )

    degraded = HealthResponse(
        status="degraded",
        api="ok",
        database="error",
        environment=settings.app_env,
    )
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=degraded.model_dump(),
    )
