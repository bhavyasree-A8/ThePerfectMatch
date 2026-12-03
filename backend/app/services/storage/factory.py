from app.core.config import Settings, get_settings
from app.services.storage.base import StorageBackend
from app.services.storage.local import LocalStorageBackend
from app.services.storage.supabase import SupabaseStorageBackend


def get_storage_backend(settings: Settings | None = None) -> StorageBackend:
    """Instantiate the configured storage backend (local disk or private Supabase bucket)."""
    cfg = settings if settings is not None else get_settings()
    if cfg.storage_backend == "local":
        return LocalStorageBackend(cfg.upload_dir)

    if not cfg.supabase_url or not cfg.supabase_service_role_key:
        raise ValueError("Supabase storage requires SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY.")

    return SupabaseStorageBackend(
        supabase_url=cfg.supabase_url,
        service_role_key=cfg.supabase_service_role_key.get_secret_value(),
        bucket=cfg.supabase_storage_bucket,
    )
