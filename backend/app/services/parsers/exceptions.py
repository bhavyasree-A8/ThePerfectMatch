class ResumeError(Exception):
    """Base error for resume validation and text extraction failures."""


class InvalidFilenameError(ResumeError):
    """Raised when the uploaded file has a missing or invalid filename."""


class EmptyFileError(ResumeError):
    """Raised when the uploaded file contains zero bytes."""


class FileTooLargeError(ResumeError):
    """Raised when the uploaded file exceeds the configured size limit."""


class UnsupportedFileTypeError(ResumeError):
    """Raised when the file extension or binary signature is not supported."""


class ZipBombError(ResumeError):
    """Raised when a DOCX archive exceeds safe decompression limits."""


class CorruptedResumeError(ResumeError):
    """Raised when a PDF or DOCX file cannot be parsed due to corruption."""


class EncryptedResumeError(ResumeError):
    """Raised when a PDF is password-protected or encrypted."""


class EmptyOrScannedResumeError(ResumeError):
    """Raised when no usable text can be extracted (e.g., scanned image-only PDF)."""
