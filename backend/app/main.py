from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.candidate import router as candidate_router
from app.api.routes.health import router as health_router
from app.api.routes.job import router as job_router
from app.core.config import get_settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()
    app = FastAPI(title="ThePerfectMatch API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, prefix="/api")
    app.include_router(candidate_router, prefix="/api")
    app.include_router(job_router, prefix="/api")
    return app


app = create_app()
