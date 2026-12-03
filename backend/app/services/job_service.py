import math
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job, SavedJob
from app.schemas.job import (
    JobDetailResponse,
    JobFacetsResponse,
    JobListResponse,
    JobMatchResponse,
    JobSortOption,
    JobSummaryResponse,
    MatchBreakdownResponse,
    SaveJobResponse,
)
from app.services.candidate_service import ResourceNotFoundError, get_profile_for_owner
from app.services.matching import JobMatchResult, evaluate_job_match, normalize_skill


@dataclass(frozen=True)
class JobQueryFilters:
    """Filter and pagination parameters for job discovery."""

    q: str | None = None
    role: str | None = None
    company: str | None = None
    location: str | None = None
    work_mode: str | None = None
    experience_level: str | None = None
    skills: tuple[str, ...] = ()
    saved_only: bool = False
    sort_by: JobSortOption = "match_score"
    page: int = 1
    page_size: int = 20


def _to_match_response(result: JobMatchResult) -> JobMatchResponse:
    breakdown = None
    if result.breakdown is not None:
        breakdown = MatchBreakdownResponse(
            required_skills_score=result.breakdown.required_skills_score,
            preferred_skills_score=result.breakdown.preferred_skills_score,
            experience_score=result.breakdown.experience_score,
            role_relevance_score=result.breakdown.role_relevance_score,
        )
    return JobMatchResponse(
        profile_available=result.profile_available,
        match_score=result.match_score,
        breakdown=breakdown,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        matched_preferred_skills=result.matched_preferred_skills,
        estimated_experience_years=result.estimated_experience_years,
        explanation=result.explanation,
    )


def _to_summary_response(
    job: Job,
    match_result: JobMatchResult,
    saved_entry: SavedJob | None,
) -> JobSummaryResponse:
    return JobSummaryResponse(
        id=job.id,
        external_id=job.external_id,
        title=job.title,
        company=job.company,
        location=job.location,
        work_mode=job.work_mode,
        employment_type=job.employment_type,
        role_category=job.role_category,
        experience_level=job.experience_level,
        min_experience_years=job.min_experience_years,
        max_experience_years=job.max_experience_years,
        summary=job.summary,
        required_skills=list(job.required_skills or []),
        preferred_skills=list(job.preferred_skills or []),
        external_apply_url=job.external_apply_url,
        source_url=job.source_url,
        verification_status=job.verification_status,
        verified_at=job.verified_at,
        verification_notes=job.verification_notes,
        is_saved=saved_entry is not None,
        saved_at=saved_entry.created_at if saved_entry is not None else None,
        match=_to_match_response(match_result),
    )


def _matches_filters(job: Job, filters: JobQueryFilters, is_saved: bool) -> bool:
    if filters.saved_only and not is_saved:
        return False

    if filters.work_mode and job.work_mode.lower() != filters.work_mode.strip().lower():
        return False

    if (
        filters.experience_level
        and job.experience_level.lower() != filters.experience_level.strip().lower()
    ):
        return False

    if filters.company and filters.company.strip().lower() not in job.company.lower():
        return False

    if filters.location and filters.location.strip().lower() not in job.location.lower():
        return False

    if filters.role:
        role_needle = filters.role.strip().lower()
        role_cat_norm = job.role_category.lower().replace("_", " ")
        if (
            role_needle not in job.title.lower()
            and role_needle != job.role_category.lower()
            and role_needle not in role_cat_norm
        ):
            return False

    if filters.skills:
        job_skill_keys = {
            normalize_skill(s)
            for s in [*(job.required_skills or []), *(job.preferred_skills or [])]
            if isinstance(s, str) and s.strip()
        }
        required_filter_keys = {normalize_skill(s) for s in filters.skills if s.strip()}
        if not required_filter_keys.issubset(job_skill_keys):
            return False

    if filters.q:
        needle = filters.q.strip().lower()
        searchable = " ".join(
            [
                job.title,
                job.company,
                job.location,
                job.role_category,
                job.summary,
                job.description,
                *(job.required_skills or []),
                *(job.preferred_skills or []),
            ]
        ).lower()
        if needle not in searchable:
            return False

    return True


def _build_facets(active_jobs: list[Job]) -> JobFacetsResponse:
    return JobFacetsResponse(
        companies=sorted({job.company for job in active_jobs}),
        locations=sorted({job.location for job in active_jobs}),
        role_categories=sorted({job.role_category for job in active_jobs}),
        work_modes=sorted({job.work_mode for job in active_jobs}),
        experience_levels=sorted({job.experience_level for job in active_jobs}),
    )


def list_jobs_for_owner(
    db: Session,
    owner_id: str,
    filters: JobQueryFilters,
) -> JobListResponse:
    """List active curated jobs with filtering, pagination, save state, and match scores."""
    active_jobs = list(
        db.scalars(select(Job).where(Job.is_active.is_(True)).order_by(Job.id.asc())).all()
    )
    saved_entries = db.scalars(select(SavedJob).where(SavedJob.owner_id == owner_id)).all()
    saved_by_job_id = {entry.job_id: entry for entry in saved_entries}

    profile = get_profile_for_owner(db, owner_id)
    profile_available = profile is not None

    matched_rows: list[tuple[Job, JobMatchResult, SavedJob | None]] = []
    for job in active_jobs:
        saved_entry = saved_by_job_id.get(job.id)
        if not _matches_filters(job, filters, saved_entry is not None):
            continue
        match_result = evaluate_job_match(job, profile)
        matched_rows.append((job, match_result, saved_entry))

    if filters.saved_only and filters.sort_by == "newest":
        matched_rows.sort(
            key=lambda row: (
                row[2].created_at if row[2] is not None else row[0].created_at,
                row[0].id,
            ),
            reverse=True,
        )
    elif filters.sort_by == "newest":
        matched_rows.sort(key=lambda row: (row[0].created_at, row[0].id), reverse=True)
    elif filters.sort_by == "title":
        matched_rows.sort(key=lambda row: (row[0].title.lower(), row[0].id))
    else:
        matched_rows.sort(
            key=lambda row: (
                -(row[1].match_score if row[1].match_score is not None else -1),
                row[0].id,
            )
        )

    total = len(matched_rows)
    total_pages = max(1, math.ceil(total / filters.page_size)) if total > 0 else 0
    offset = (filters.page - 1) * filters.page_size
    page_rows = matched_rows[offset : offset + filters.page_size]

    items = [
        _to_summary_response(job, match_result, saved_entry)
        for job, match_result, saved_entry in page_rows
    ]

    return JobListResponse(
        items=items,
        total=total,
        page=filters.page,
        page_size=filters.page_size,
        total_pages=total_pages,
        profile_available=profile_available,
        available_filters=_build_facets(active_jobs),
    )


def get_job_detail_for_owner(
    db: Session,
    owner_id: str,
    job_id: int,
) -> JobDetailResponse:
    """Retrieve full job detail and deterministic match breakdown for the owner."""
    job = db.scalar(select(Job).where(Job.id == job_id, Job.is_active.is_(True)))
    if job is None:
        raise ResourceNotFoundError("Job not found.")

    saved_entry = db.scalar(
        select(SavedJob).where(SavedJob.owner_id == owner_id, SavedJob.job_id == job.id)
    )
    profile = get_profile_for_owner(db, owner_id)
    match_result = evaluate_job_match(job, profile)

    return JobDetailResponse(
        id=job.id,
        external_id=job.external_id,
        title=job.title,
        company=job.company,
        location=job.location,
        work_mode=job.work_mode,
        employment_type=job.employment_type,
        role_category=job.role_category,
        experience_level=job.experience_level,
        min_experience_years=job.min_experience_years,
        max_experience_years=job.max_experience_years,
        summary=job.summary,
        description=job.description,
        required_skills=list(job.required_skills or []),
        preferred_skills=list(job.preferred_skills or []),
        external_apply_url=job.external_apply_url,
        source_url=job.source_url,
        verification_status=job.verification_status,
        verified_at=job.verified_at,
        verification_notes=job.verification_notes,
        is_saved=saved_entry is not None,
        saved_at=saved_entry.created_at if saved_entry is not None else None,
        match=_to_match_response(match_result),
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def save_job_for_owner(db: Session, owner_id: str, job_id: int) -> SaveJobResponse:
    """Bookmark an active job for the authenticated user (idempotent)."""
    job = db.scalar(select(Job).where(Job.id == job_id, Job.is_active.is_(True)))
    if job is None:
        raise ResourceNotFoundError("Job not found.")

    existing = db.scalar(
        select(SavedJob).where(SavedJob.owner_id == owner_id, SavedJob.job_id == job_id)
    )
    if existing is None:
        existing = SavedJob(owner_id=owner_id, job_id=job_id)
        db.add(existing)
        db.commit()
        db.refresh(existing)

    return SaveJobResponse(job_id=job_id, is_saved=True, saved_at=existing.created_at)


def unsave_job_for_owner(db: Session, owner_id: str, job_id: int) -> SaveJobResponse:
    """Remove a job bookmark for the authenticated user (idempotent)."""
    job = db.scalar(select(Job).where(Job.id == job_id, Job.is_active.is_(True)))
    if job is None:
        raise ResourceNotFoundError("Job not found.")

    existing = db.scalar(
        select(SavedJob).where(SavedJob.owner_id == owner_id, SavedJob.job_id == job_id)
    )
    if existing is not None:
        db.delete(existing)
        db.commit()

    return SaveJobResponse(job_id=job_id, is_saved=False, saved_at=None)
