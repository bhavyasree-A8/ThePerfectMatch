from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import set_committed_value

from app.models.candidate import CandidateProfile, ResumeDocument
from app.schemas.candidate import (
    CandidateProfileResponse,
    CandidateProfileUpdate,
    ResumeDetailResponse,
    ResumeUploadResponse,
)
from app.services.parsers import (
    extract_resume_text,
    parse_resume_text,
    validate_upload_file,
)
from app.services.storage import StorageBackend


class ResourceNotFoundError(Exception):
    """Raised when a requested profile or resume does not exist or belongs to another user."""


def _find_resume_by_hash(db: Session, owner_id: str, sha256_hash: str) -> ResumeDocument | None:
    stmt = select(ResumeDocument).where(
        ResumeDocument.owner_id == owner_id,
        ResumeDocument.sha256_hash == sha256_hash,
    )
    return db.scalar(stmt)


def get_profile_for_owner(db: Session, owner_id: str) -> CandidateProfile | None:
    """Return the saved CandidateProfile for owner_id, enforcing active_resume ownership."""
    stmt = (
        select(CandidateProfile)
        .options(selectinload(CandidateProfile.active_resume))
        .where(CandidateProfile.owner_id == owner_id)
    )
    profile = db.scalar(stmt)
    if (
        profile is not None
        and profile.active_resume is not None
        and profile.active_resume.owner_id != profile.owner_id
    ):
        # Defense in depth: never surface resume metadata belonging to another owner.
        set_committed_value(profile, "active_resume", None)
        set_committed_value(profile, "active_resume_id", None)
    return profile


def get_resume_for_owner(db: Session, owner_id: str, resume_id: int) -> ResumeDocument:
    """Return a ResumeDocument only if owned by owner_id."""
    stmt = select(ResumeDocument).where(
        ResumeDocument.id == resume_id,
        ResumeDocument.owner_id == owner_id,
    )
    resume = db.scalar(stmt)
    if resume is None:
        raise ResourceNotFoundError("Resume not found.")
    return resume


def read_resume_file_for_owner(
    db: Session,
    storage: StorageBackend,
    owner_id: str,
    resume_id: int,
) -> tuple[ResumeDocument, bytes]:
    """Fetch original resume metadata and bytes from storage for the owning user."""
    resume = get_resume_for_owner(db, owner_id, resume_id)
    content = storage.read(resume.storage_path)
    return resume, content


def upsert_profile_for_owner(
    db: Session,
    owner_id: str,
    payload: CandidateProfileUpdate,
) -> CandidateProfile:
    """Create or update the authenticated user's CandidateProfile."""
    if payload.active_resume_id is not None:
        get_resume_for_owner(db, owner_id, payload.active_resume_id)

    profile = get_profile_for_owner(db, owner_id)
    if profile is None:
        profile = CandidateProfile(owner_id=owner_id)
        db.add(profile)

    profile.full_name = payload.full_name
    profile.email = payload.email
    profile.phone = payload.phone
    profile.summary = payload.summary
    profile.skills = list(payload.skills)
    profile.education = [item.model_dump() for item in payload.education]
    profile.experience = [item.model_dump() for item in payload.experience]
    profile.projects = [item.model_dump() for item in payload.projects]
    profile.achievements = list(payload.achievements)
    profile.active_resume_id = payload.active_resume_id

    db.commit()
    return get_profile_for_owner(db, owner_id) or profile


async def upload_and_parse_resume(
    db: Session,
    storage: StorageBackend,
    owner_id: str,
    upload_file: UploadFile,
    max_size_bytes: int,
) -> ResumeUploadResponse:
    """Validate, extract, parse, store, and persist an uploaded resume safely."""
    validated = await validate_upload_file(upload_file, max_size_bytes=max_size_bytes)
    extracted = extract_resume_text(validated.content, validated.extension)
    parsed = parse_resume_text(extracted.text)

    combined_warnings = list(dict.fromkeys([*extracted.warnings, *parsed.warnings]))

    existing_resume = _find_resume_by_hash(db, owner_id, validated.sha256_hash)
    is_duplicate = existing_resume is not None
    new_storage_key: str | None = None

    if existing_resume is None:
        new_storage_key = f"{owner_id}/{uuid4().hex}.{validated.extension}"
        storage.save(new_storage_key, validated.content, validated.mime_type)
        resume_doc = ResumeDocument(
            owner_id=owner_id,
            original_filename=validated.original_filename,
            file_extension=validated.extension,
            mime_type=validated.mime_type,
            file_size_bytes=validated.file_size_bytes,
            sha256_hash=validated.sha256_hash,
            storage_path=new_storage_key,
            raw_text=parsed.raw_text,
            extraction_status=parsed.extraction_status,
            extraction_warnings=combined_warnings,
        )
        db.add(resume_doc)
    else:
        resume_doc = existing_resume

    profile_created = False
    try:
        db.flush()
        existing_profile = get_profile_for_owner(db, owner_id)
        if existing_profile is None:
            profile_created = True
            profile_data = parsed.profile
            new_profile = CandidateProfile(
                owner_id=owner_id,
                full_name=profile_data.full_name,
                email=profile_data.email,
                phone=profile_data.phone,
                summary=profile_data.summary,
                skills=list(profile_data.skills),
                education=[item.model_dump() for item in profile_data.education],
                experience=[item.model_dump() for item in profile_data.experience],
                projects=[item.model_dump() for item in profile_data.projects],
                achievements=list(profile_data.achievements),
                active_resume_id=resume_doc.id,
            )
            db.add(new_profile)

        db.commit()
    except Exception:
        db.rollback()
        if new_storage_key is not None:
            try:
                storage.delete(new_storage_key)
            except Exception:
                pass
        raise

    db.refresh(resume_doc)
    saved_profile = get_profile_for_owner(db, owner_id)
    assert saved_profile is not None

    return ResumeUploadResponse(
        resume=ResumeDetailResponse.model_validate(resume_doc),
        parsed_profile=parsed.profile,
        saved_profile=CandidateProfileResponse.model_validate(saved_profile),
        profile_created=profile_created,
        is_duplicate=is_duplicate,
        warnings=combined_warnings,
    )
