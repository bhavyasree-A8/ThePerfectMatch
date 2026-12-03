from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MatchBreakdownResponse(BaseModel):
    """Component weights explaining the 0-100 deterministic match score."""

    required_skills_score: int
    preferred_skills_score: int
    experience_score: int
    role_relevance_score: int


class JobMatchResponse(BaseModel):
    """Explainable match evaluation for a job against the current user's profile."""

    profile_available: bool
    match_score: int | None = None
    breakdown: MatchBreakdownResponse | None = None
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    matched_preferred_skills: list[str] = Field(default_factory=list)
    estimated_experience_years: float | None = None
    explanation: list[str] = Field(default_factory=list)


class JobSummaryResponse(BaseModel):
    """Job listing summary with verification provenance, save state, and match score."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    external_id: str
    title: str
    company: str
    location: str
    work_mode: str
    employment_type: str
    role_category: str
    experience_level: str
    min_experience_years: int
    max_experience_years: int | None = None
    summary: str
    required_skills: list[str]
    preferred_skills: list[str]
    external_apply_url: str
    source_url: str
    verification_status: str
    verified_at: date | None = None
    verification_notes: str | None = None
    is_saved: bool = False
    saved_at: datetime | None = None
    match: JobMatchResponse


class JobDetailResponse(JobSummaryResponse):
    """Full job listing detail including full description and timestamps."""

    description: str
    created_at: datetime
    updated_at: datetime


class JobFacetsResponse(BaseModel):
    """Distinct filter values available across active job listings."""

    companies: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    role_categories: list[str] = Field(default_factory=list)
    work_modes: list[str] = Field(default_factory=list)
    experience_levels: list[str] = Field(default_factory=list)


class JobListResponse(BaseModel):
    """Paginated list of jobs enriched with match evaluations and filter facets."""

    items: list[JobSummaryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    profile_available: bool
    available_filters: JobFacetsResponse


class SaveJobResponse(BaseModel):
    """Result of saving or unsaving a job for the authenticated user."""

    job_id: int
    is_saved: bool
    saved_at: datetime | None = None


JobSortOption = Literal["match_score", "newest", "title"]
WorkModeOption = Literal["remote", "hybrid", "onsite"]
ExperienceLevelOption = Literal["internship", "entry", "mid", "senior"]
