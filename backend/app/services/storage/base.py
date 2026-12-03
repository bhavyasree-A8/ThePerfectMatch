from typing import Protocol


class StorageError(Exception):
    """Base error for resume file storage operations."""


class StoredFileNotFoundError(StorageError):
    """Raised when a requested file key does not exist in storage."""


class StorageBackend(Protocol):
    """Storage abstraction supporting local filesystem and private Supabase Storage."""

    def save(self, key: str, content: bytes, content_type: str) -> None:
        """Persist file bytes under the given storage key."""
        ...

    def read(self, key: str) -> bytes:
        """Retrieve file bytes for the given storage key."""
        ...

    def delete(self, key: str) -> None:
        """Delete the stored object if it exists (idempotent)."""
        ...
