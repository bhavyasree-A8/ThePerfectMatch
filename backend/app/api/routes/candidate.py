import re
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.schemas.candidate import (
    CandidateProfileResponse,
    CandidateProfileUpdate,
    ResumeDetailResponse,
    ResumeUploadResponse,
)
from app.services.candidate_service import (
    ResourceNotFoundError,
    get_profile_for_owner,
    get_resume_for_owner,
    read_resume_file_for_owner,
    upload_and_parse_resume,
    upsert_profile_for_owner,
)
from app.services.parsers import (
    CorruptedResumeError,
    EmptyFileError,
    EmptyOrScannedResumeError,
    EncryptedResumeError,
    FileTooLargeError,
    InvalidFilenameError,
    UnsupportedFileTypeError,
    ZipBombError,
)
from app.services.storage import (
    StorageBackend,
    StorageError,
    StoredFileNotFoundError,
    get_storage_backend,
)

router = APIRouter(tags=["candidate"])


def get_storage(settings: Annotated[Settings, Depends(get_settings)]) -> StorageBackend:
    """FastAPI dependency providing the configured storage backend."""
    return get_storage_backend(settings)


def _safe_download_filename(filename: str) -> str:
    cleaned = re.sub(r'[^A-Za-z0-9._ -]+', "_", filename).strip()
    return cleaned or "resume"


@router.post(
    "/resumes/upload",
    response_model=ResumeUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(
    file: Annotated[UploadFile, File(...)],
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
    storage: Annotated[StorageBackend, Depends(get_storage)],
) -> ResumeUploadResponse:
    """Upload a PDF/DOCX resume, extract & parse fields, and persist safely."""
    try:
        return await upload_and_parse_resume(
            db=db,
            storage=storage,
            owner_id=current_user.user_id,
            upload_file=file,
            max_size_bytes=settings.max_upload_size_bytes,
        )
    except (InvalidFilenameError, EmptyFileError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except FileTooLargeError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail=str(exc)
        ) from exc
    except UnsupportedFileTypeError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(exc)
        ) from exc
    except (
        ZipBombError,
        CorruptedResumeError,
        EncryptedResumeError,
        EmptyOrScannedResumeError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
        ) from exc
    except StorageError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Resume storage service is temporarily unavailable.",
        ) from exc


@router.get("/resumes/{resume_id}", response_model=ResumeDetailResponse)
def get_resume(
    resume_id: int,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ResumeDetailResponse:
    """Retrieve metadata and preserved raw text for a resume owned by the caller."""
    try:
        resume = get_resume_for_owner(db, current_user.user_id, resume_id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ResumeDetailResponse.model_validate(resume)


@router.get("/resumes/{resume_id}/file")
def download_resume_file(
    resume_id: int,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    storage: Annotated[StorageBackend, Depends(get_storage)],
) -> Response:
    """Download the original uploaded resume file if owned by the caller."""
    try:
        resume, content = read_resume_file_for_owner(
            db=db,
            storage=storage,
            owner_id=current_user.user_id,
            resume_id=resume_id,
        )
    except (ResourceNotFoundError, StoredFileNotFoundError) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        ) from exc
    except StorageError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Resume storage service is temporarily unavailable.",
        ) from exc

    safe_name = _safe_download_filename(resume.original_filename)
    return Response(
        content=content,
        media_type=resume.mime_type,
        headers={
            "Content-Disposition": f'attachment; filename="{safe_name}"',
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/profile", response_model=CandidateProfileResponse)
def get_profile(
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CandidateProfileResponse:
    """Retrieve the authenticated user's saved candidate profile."""
    profile = get_profile_for_owner(db, current_user.user_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate profile not found.",
        )
    return CandidateProfileResponse.model_validate(profile)


@router.put("/profile", response_model=CandidateProfileResponse)
def update_profile(
    payload: CandidateProfileUpdate,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CandidateProfileResponse:
    """Create or update the authenticated user's candidate profile."""
    try:
        profile = upsert_profile_for_owner(db, current_user.user_id, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return CandidateProfileResponse.model_validate(profile)
