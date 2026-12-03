import hashlib
import io
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from fastapi import UploadFile

from app.services.parsers.exceptions import (
    CorruptedResumeError,
    EmptyFileError,
    FileTooLargeError,
    InvalidFilenameError,
    UnsupportedFileTypeError,
    ZipBombError,
)

ResumeExtension = Literal["pdf", "docx"]

ALLOWED_MIME_TYPES: dict[ResumeExtension, str] = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

PDF_MAGIC = b"%PDF-"
ZIP_MAGIC = b"PK\x03\x04"
REQUIRED_DOCX_ENTRIES = {"[Content_Types].xml", "word/document.xml"}

MAX_DOCX_ENTRIES = 500
MAX_DOCX_UNCOMPRESSED_BYTES = 25 * 1024 * 1024  # 25 MB decompressed cap
MAX_DOCX_COMPRESSION_RATIO = 100
RATIO_CHECK_MIN_UNCOMPRESSED_BYTES = 1 * 1024 * 1024  # Check ratio above 1 MB
READ_CHUNK_SIZE = 64 * 1024


@dataclass(frozen=True)
class ValidatedResumeFile:
    """Validated resume payload and metadata ready for extraction and storage."""

    original_filename: str
    extension: ResumeExtension
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    content: bytes


def sanitize_filename(filename: str | None) -> str:
    """Strip directory paths and control characters from a user-supplied filename."""
    if not filename:
        raise InvalidFilenameError("Uploaded file must have a valid filename.")

    # Handle both Windows and POSIX separators regardless of host OS.
    basename = filename.replace("\\", "/").split("/")[-1]
    cleaned = re.sub(r"[\x00-\x1f\x7f]+", "", basename).strip()
    if not cleaned or cleaned in {".", ".."}:
        raise InvalidFilenameError("Uploaded file must have a valid filename.")

    return cleaned[:255]


def extract_supported_extension(filename: str) -> ResumeExtension:
    """Validate and normalize the file extension to 'pdf' or 'docx'."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix == ".docx":
        return "docx"
    raise UnsupportedFileTypeError("Unsupported file type. Please upload a .pdf or .docx resume.")


async def read_upload_bounded(
    upload_file: UploadFile,
    max_size_bytes: int,
    chunk_size: int = READ_CHUNK_SIZE,
) -> bytes:
    """Read an UploadFile in chunks, aborting before exceeding max_size_bytes."""
    chunks: list[bytes] = []
    total_read = 0

    while True:
        chunk = await upload_file.read(chunk_size)
        if not chunk:
            break
        total_read += len(chunk)
        if total_read > max_size_bytes:
            raise FileTooLargeError(
                f"Uploaded file exceeds the maximum allowed size of {max_size_bytes} bytes."
            )
        chunks.append(chunk)

    if total_read == 0:
        raise EmptyFileError("Uploaded file is empty.")

    return b"".join(chunks)


def _validate_pdf_signature(content: bytes) -> None:
    if not content.startswith(PDF_MAGIC):
        raise UnsupportedFileTypeError(
            "File content does not match a valid PDF signature (%PDF-)."
        )


def _validate_docx_archive(content: bytes) -> None:
    if not content.startswith(ZIP_MAGIC):
        raise UnsupportedFileTypeError(
            "File content does not match a valid DOCX archive signature."
        )

    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = archive.infolist()
            if len(infos) > MAX_DOCX_ENTRIES:
                raise ZipBombError("DOCX archive contains too many entries.")

            entry_names = {info.filename for info in infos}
            if not REQUIRED_DOCX_ENTRIES.issubset(entry_names):
                raise UnsupportedFileTypeError(
                    "Archive is missing required DOCX structure (word/document.xml)."
                )

            declared_total = sum(max(info.file_size, 0) for info in infos)
            if declared_total > MAX_DOCX_UNCOMPRESSED_BYTES:
                raise ZipBombError("DOCX uncompressed content exceeds safe size limits.")

            # Stream entries with a hard byte budget to catch spoofed ZIP header sizes.
            actual_total = 0
            for info in infos:
                if info.is_dir():
                    continue
                with archive.open(info, "r") as member:
                    while True:
                        block = member.read(READ_CHUNK_SIZE)
                        if not block:
                            break
                        actual_total += len(block)
                        if actual_total > MAX_DOCX_UNCOMPRESSED_BYTES:
                            raise ZipBombError(
                                "DOCX uncompressed content exceeds safe size limits."
                            )

            if (
                actual_total >= RATIO_CHECK_MIN_UNCOMPRESSED_BYTES
                and actual_total / max(len(content), 1) > MAX_DOCX_COMPRESSION_RATIO
            ):
                raise ZipBombError("DOCX compression ratio exceeds safe limits.")
    except (zipfile.BadZipFile, RuntimeError, ValueError) as exc:
        raise CorruptedResumeError("Unable to open DOCX archive; file may be corrupted.") from exc


def validate_resume_bytes(
    filename: str | None,
    content: bytes,
    max_size_bytes: int,
) -> ValidatedResumeFile:
    """Validate filename, size bounds, binary signature, and compute SHA-256 hash."""
    clean_name = sanitize_filename(filename)
    extension = extract_supported_extension(clean_name)

    file_size = len(content)
    if file_size == 0:
        raise EmptyFileError("Uploaded file is empty.")
    if file_size > max_size_bytes:
        raise FileTooLargeError(
            f"Uploaded file exceeds the maximum allowed size of {max_size_bytes} bytes."
        )

    if extension == "pdf":
        _validate_pdf_signature(content)
    else:
        _validate_docx_archive(content)

    sha256_hash = hashlib.sha256(content).hexdigest()
    return ValidatedResumeFile(
        original_filename=clean_name,
        extension=extension,
        mime_type=ALLOWED_MIME_TYPES[extension],
        file_size_bytes=file_size,
        sha256_hash=sha256_hash,
        content=content,
    )


async def validate_upload_file(
    upload_file: UploadFile,
    max_size_bytes: int,
) -> ValidatedResumeFile:
    """Read an UploadFile safely within size limits and validate its type and structure."""
    clean_name = sanitize_filename(upload_file.filename)
    extract_supported_extension(clean_name)
    content = await read_upload_bounded(upload_file, max_size_bytes=max_size_bytes)
    return validate_resume_bytes(
        filename=clean_name,
        content=content,
        max_size_bytes=max_size_bytes,
    )
