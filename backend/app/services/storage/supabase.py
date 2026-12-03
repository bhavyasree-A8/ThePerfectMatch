from urllib.parse import quote

import httpx

from app.services.storage.base import StorageError, StoredFileNotFoundError


class SupabaseStorageBackend:
    """Private Supabase Storage bucket backend using server-side service-role credentials."""

    def __init__(
        self,
        supabase_url: str,
        service_role_key: str,
        bucket: str,
        client: httpx.Client | None = None,
    ) -> None:
        self.base_url = supabase_url.rstrip("/")
        self._service_role_key = service_role_key
        self.bucket = bucket.strip()
        self._client = client

    def _headers(self, content_type: str | None = None) -> dict[str, str]:
        headers = {
            "Authorization": f"Bearer {self._service_role_key}",
            "apikey": self._service_role_key,
        }
        if content_type:
            headers["Content-Type"] = content_type
        return headers

    def _object_url(self, key: str, *, authenticated_read: bool = False) -> str:
        clean_key = key.strip().lstrip("/")
        if not clean_key or ".." in clean_key.split("/"):
            raise StorageError("Invalid storage key.")
        quoted_key = quote(clean_key, safe="/")
        quoted_bucket = quote(self.bucket, safe="")
        prefix = "object/authenticated" if authenticated_read else "object"
        return f"{self.base_url}/storage/v1/{prefix}/{quoted_bucket}/{quoted_key}"

    def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        if self._client is not None:
            return self._client.request(method, url, **kwargs)
        with httpx.Client(timeout=15.0) as client:
            return client.request(method, url, **kwargs)

    def save(self, key: str, content: bytes, content_type: str) -> None:
        headers = self._headers(content_type=content_type)
        headers["x-upsert"] = "false"
        try:
            response = self._request(
                "POST",
                self._object_url(key),
                headers=headers,
                content=content,
            )
        except httpx.HTTPError as exc:
            raise StorageError("Failed to upload resume to remote storage.") from exc

        if response.status_code not in {200, 201}:
            raise StorageError(
                f"Remote storage upload failed with HTTP {response.status_code}."
            )

    def read(self, key: str) -> bytes:
        try:
            response = self._request(
                "GET",
                self._object_url(key, authenticated_read=True),
                headers=self._headers(),
            )
        except httpx.HTTPError as exc:
            raise StorageError("Failed to read resume from remote storage.") from exc

        if response.status_code == 404:
            raise StoredFileNotFoundError("Stored resume file not found.")
        if response.status_code != 200:
            raise StorageError(
                f"Remote storage download failed with HTTP {response.status_code}."
            )
        return response.content

    def delete(self, key: str) -> None:
        try:
            response = self._request(
                "DELETE",
                self._object_url(key),
                headers=self._headers(),
            )
        except httpx.HTTPError as exc:
            raise StorageError("Failed to delete resume from remote storage.") from exc

        if response.status_code not in {200, 204, 404}:
            raise StorageError(
                f"Remote storage delete failed with HTTP {response.status_code}."
            )
