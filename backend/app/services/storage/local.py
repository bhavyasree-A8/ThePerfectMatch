from pathlib import Path

from app.services.storage.base import StorageError, StoredFileNotFoundError


class LocalStorageBackend:
    """Local filesystem storage backend for development and automated tests."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir.resolve()

    def _resolve_key(self, key: str) -> Path:
        clean_key = key.strip().lstrip("/\\")
        if not clean_key:
            raise StorageError("Storage key must not be empty.")
        target = (self.base_dir / clean_key).resolve()
        if not target.is_relative_to(self.base_dir):
            raise StorageError("Invalid storage key escapes upload directory.")
        return target

    def save(self, key: str, content: bytes, content_type: str) -> None:  # noqa: ARG002
        target = self._resolve_key(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def read(self, key: str) -> bytes:
        target = self._resolve_key(key)
        if not target.is_file():
            raise StoredFileNotFoundError("Stored resume file not found.")
        return target.read_bytes()

    def delete(self, key: str) -> None:
        target = self._resolve_key(key)
        if target.is_file():
            target.unlink()
