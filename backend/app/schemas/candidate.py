from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _clean_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _dedupe_str_list(values: list[str]) -> list[str]:
    seen: set[str] = set()
    cleaned: list[str] = []
    for item in values:
        stripped = item.strip()
        if not stripped:
            continue
        key = stripped.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(stripped)
    return cleaned


class EducationItem(BaseModel):
    """Structured education entry extracted from a resume or edited by the candidate."""

    degree: str | None = None
    institution: str | None = None
    dates: str | None = None
    grade: str | None = None

    @field_validator("degree", "institution", "dates", "grade", mode="before")
    @classmethod
    def _strip_optional(cls, value: str | None) -> str | None:
        return _clean_optional_text(value)


class ExperienceItem(BaseModel):
    """Structured work or internship experience entry."""

    organization: str | None = None
    role: str | None = None
    dates: str | None = None
    description: str | None = None

    @field_validator("organization", "role", "dates", "description", mode="before")
    @classmethod
    def _strip_optional(cls, value: str | None) -> str | None:
        return _clean_optional_text(value)


class ProjectItem(BaseModel):
    """Structured project entry extracted from a resume or edited by the candidate."""

    name: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)

    @field_validator("name", "description", mode="before")
    @classmethod
    def _strip_optional(cls, value: str | None) -> str | None:
        return _clean_optional_text(value)

    @field_validator("technologies", mode="after")
    @classmethod
    def _clean_technologies(cls, value: list[str]) -> list[str]:
        return _dedupe_str_list(value)


class CandidateProfileData(BaseModel):
    """Structured candidate profile fields extracted conservatively from resume text."""

    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    summary: str | None = None
    skills: list[str] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)

    @field_validator("full_name", "email", "phone", "summary", mode="before")
    @classmethod
    def _strip_optional(cls, value: str | None) -> str | None:
        return _clean_optional_text(value)

    @field_validator("skills", "achievements", mode="after")
    @classmethod
    def _clean_lists(cls, value: list[str]) -> list[str]:
        return _dedupe_str_list(value)


class ParsedResumeResult(BaseModel):
    """Result of deterministic resume parsing, preserving raw text and warnings."""

    profile: CandidateProfileData
    raw_text: str
    extraction_status: Literal["success", "partial", "failed"]
    warnings: list[str] = Field(default_factory=list)


class ResumeMetadataResponse(BaseModel):
    """Public metadata for an uploaded resume belonging to the authenticated user."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    file_extension: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    extraction_status: str
    extraction_warnings: list[str]
    created_at: datetime


class ResumeDetailResponse(ResumeMetadataResponse):
    """Detailed resume record including preserved extracted raw text."""

    raw_text: str


class CandidateProfileUpdate(CandidateProfileData):
    """Payload for saving or updating the authenticated user's candidate profile."""

    active_resume_id: int | None = None


class CandidateProfileResponse(CandidateProfileData):
    """Persisted candidate profile returned to the authenticated owner."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    active_resume_id: int | None = None
    active_resume: ResumeMetadataResponse | None = None
    created_at: datetime
    updated_at: datetime


class ResumeUploadResponse(BaseModel):
    """Response returned after uploading, validating, extracting, and parsing a resume."""

    resume: ResumeDetailResponse
    parsed_profile: CandidateProfileData
    saved_profile: CandidateProfileResponse
    profile_created: bool
    is_duplicate: bool
    warnings: list[str] = Field(default_factory=list)
