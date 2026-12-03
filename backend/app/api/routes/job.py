from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.database import get_db
from app.schemas.job import (
    ExperienceLevelOption,
    JobDetailResponse,
    JobListResponse,
    JobSortOption,
    SaveJobResponse,
    WorkModeOption,
)
from app.services.candidate_service import ResourceNotFoundError
from app.services.job_service import (
    JobQueryFilters,
    get_job_detail_for_owner,
    list_jobs_for_owner,
    save_job_for_owner,
    unsave_job_for_owner,
)

router = APIRouter(tags=["jobs"])


def _normalize_skill_params(raw_skills: list[str] | None) -> tuple[str, ...]:
    if not raw_skills:
        return ()
    tokens: list[str] = []
    for entry in raw_skills:
        for part in entry.split(","):
            cleaned = part.strip()
            if cleaned:
                tokens.append(cleaned)
    return tuple(tokens)


@router.get("/jobs", response_model=JobListResponse)
def list_jobs(
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    q: Annotated[str | None, Query(max_length=120)] = None,
    role: Annotated[str | None, Query(max_length=80)] = None,
    company: Annotated[str | None, Query(max_length=80)] = None,
    location: Annotated[str | None, Query(max_length=80)] = None,
    work_mode: Annotated[WorkModeOption | None, Query()] = None,
    experience_level: Annotated[ExperienceLevelOption | None, Query()] = None,
    skill: Annotated[list[str] | None, Query()] = None,
    saved_only: Annotated[bool, Query()] = False,
    sort_by: Annotated[JobSortOption, Query()] = "match_score",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> JobListResponse:
    """Discover curated jobs with filters, pagination, and deterministic match scores."""
    filters = JobQueryFilters(
        q=q,
        role=role,
        company=company,
        location=location,
        work_mode=work_mode,
        experience_level=experience_level,
        skills=_normalize_skill_params(skill),
        saved_only=saved_only,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )
    return list_jobs_for_owner(db, current_user.user_id, filters)


@router.get("/jobs/saved", response_model=JobListResponse)
def list_saved_jobs(
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    sort_by: Annotated[JobSortOption, Query()] = "newest",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> JobListResponse:
    """List jobs bookmarked by the authenticated user."""
    filters = JobQueryFilters(
        saved_only=True,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )
    return list_jobs_for_owner(db, current_user.user_id, filters)


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
def get_job_detail(
    job_id: int,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> JobDetailResponse:
    """Retrieve detailed job information and explainable match breakdown."""
    try:
        return get_job_detail_for_owner(db, current_user.user_id, job_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/save", response_model=SaveJobResponse)
def save_job(
    job_id: int,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SaveJobResponse:
    """Save/bookmark a job for the authenticated user."""
    try:
        return save_job_for_owner(db, current_user.user_id, job_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/jobs/{job_id}/save", response_model=SaveJobResponse)
def unsave_job(
    job_id: int,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SaveJobResponse:
    """Remove a saved job bookmark for the authenticated user."""
    try:
        return unsave_job_for_owner(db, current_user.user_id, job_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
