import json
import re
import time

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jwt.algorithms import ECAlgorithm
from pydantic import ValidationError

from app.core.auth import SupabaseJWTVerifier, get_current_user
from app.core.config import BACKEND_DIR, Settings, resolve_database_url
from app.services.storage import (
    StorageError,
    StoredFileNotFoundError,
    SupabaseStorageBackend,
)


def test_resolve_database_url_normalizes_postgres_schemes() -> None:
    assert (
        resolve_database_url("postgres://user:pass@db.example.com:5432/postgres")
        == "postgresql+psycopg://user:pass@db.example.com:5432/postgres"
    )
    assert (
        resolve_database_url("postgresql://user:pass@db.example.com:5432/postgres")
        == "postgresql+psycopg://user:pass@db.example.com:5432/postgres"
    )


def test_production_settings_reject_local_dev_auth_storage_and_sqlite() -> None:
    with pytest.raises(ValidationError, match="AUTH_MODE=supabase"):
        Settings(
            app_env="production",
            auth_mode="local_dev",
            storage_backend="supabase",
            database_url="postgresql://user:pass@host:5432/db",
            supabase_url="https://demo.supabase.co",
            supabase_service_role_key="service-role-secret",
        )

    with pytest.raises(ValidationError, match="STORAGE_BACKEND=supabase"):
        Settings(
            app_env="production",
            auth_mode="supabase",
            storage_backend="local",
            database_url="postgresql://user:pass@host:5432/db",
            supabase_url="https://demo.supabase.co",
        )

    with pytest.raises(ValidationError, match="PostgreSQL"):
        Settings(
            app_env="production",
            auth_mode="supabase",
            storage_backend="supabase",
            database_url="sqlite:///./prod.db",
            supabase_url="https://demo.supabase.co",
            supabase_service_role_key="service-role-secret",
        )

    with pytest.raises(ValidationError, match="CORS_ORIGINS"):
        Settings(
            app_env="production",
            auth_mode="supabase",
            storage_backend="supabase",
            database_url="postgresql://user:pass@host:5432/db",
            supabase_url="https://demo.supabase.co",
            supabase_service_role_key="service-role-secret",
            cors_origins="*",
        )


def test_cors_origins_parses_comma_separated_and_json_and_strips_slashes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "CORS_ORIGINS",
        "https://theperfectmatch.pages.dev/, https://beta.example.com/",
    )
    csv_settings = Settings()
    assert csv_settings.cors_origins == [
        "https://theperfectmatch.pages.dev",
        "https://beta.example.com",
    ]

    monkeypatch.setenv("CORS_ORIGINS", '["https://app.pages.dev/"]')
    json_settings = Settings()
    assert json_settings.cors_origins == ["https://app.pages.dev"]


def test_get_current_user_blocks_local_dev_in_production_and_rejects_missing_bearer() -> None:
    bad_prod = Settings.model_construct(
        app_env="production",
        auth_mode="local_dev",
        local_dev_user_id="dev",
    )
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(credentials=None, settings=bad_prod)
    assert exc_info.value.status_code == 500

    supabase_settings = Settings(
        app_env="development",
        auth_mode="supabase",
        supabase_url="https://demo.supabase.co",
        supabase_jwt_secret="test-secret-with-at-least-32-bytes",
    )
    with pytest.raises(HTTPException) as unauth_exc:
        get_current_user(credentials=None, settings=supabase_settings)
    assert unauth_exc.value.status_code == 401

    wrong_scheme = HTTPAuthorizationCredentials(scheme="Basic", credentials="abc")
    with pytest.raises(HTTPException) as scheme_exc:
        get_current_user(credentials=wrong_scheme, settings=supabase_settings)
    assert scheme_exc.value.status_code == 401


def test_supabase_jwt_verifier_supports_hs256_and_rejects_invalid_claims() -> None:
    secret = "test-hs256-secret-that-is-32-bytes-long!"
    supabase_url = "https://demo.supabase.co"
    verifier = SupabaseJWTVerifier(
        supabase_url=supabase_url,
        jwt_secret=secret,
        audience="authenticated",
    )
    now = int(time.time())

    valid_token = jwt.encode(
        {
            "sub": "user-123",
            "email": "beta@example.com",
            "aud": "authenticated",
            "iss": f"{supabase_url}/auth/v1",
            "exp": now + 300,
        },
        secret,
        algorithm="HS256",
    )
    user = verifier.verify_token(valid_token)
    assert user.user_id == "user-123"
    assert user.email == "beta@example.com"

    expired_token = jwt.encode(
        {
            "sub": "user-123",
            "aud": "authenticated",
            "iss": f"{supabase_url}/auth/v1",
            "exp": now - 60,
        },
        secret,
        algorithm="HS256",
    )
    with pytest.raises(HTTPException) as exp_exc:
        verifier.verify_token(expired_token)
    assert exp_exc.value.status_code == 401

    wrong_aud = jwt.encode(
        {
            "sub": "user-123",
            "aud": "anon",
            "iss": f"{supabase_url}/auth/v1",
            "exp": now + 300,
        },
        secret,
        algorithm="HS256",
    )
    with pytest.raises(HTTPException) as aud_exc:
        verifier.verify_token(wrong_aud)
    assert aud_exc.value.status_code == 401

    wrong_iss = jwt.encode(
        {
            "sub": "user-123",
            "aud": "authenticated",
            "iss": "https://evil.example.com/auth/v1",
            "exp": now + 300,
        },
        secret,
        algorithm="HS256",
    )
    with pytest.raises(HTTPException) as iss_exc:
        verifier.verify_token(wrong_iss)
    assert iss_exc.value.status_code == 401


def test_supabase_jwt_verifier_supports_es256_jwks() -> None:
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_jwk = json.loads(ECAlgorithm.to_jwk(private_key.public_key()))
    public_jwk["kid"] = "key-1"
    public_jwk["use"] = "sig"
    public_jwk["alg"] = "ES256"

    supabase_url = "https://demo.supabase.co"
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, json={"keys": [public_jwk]})
        if request.url.path == "/auth/v1/.well-known/jwks.json"
        else httpx.Response(404)
    )

    with httpx.Client(transport=transport) as client:
        verifier = SupabaseJWTVerifier(
            supabase_url=supabase_url,
            jwt_secret=None,
            audience="authenticated",
            http_client=client,
        )
        token = jwt.encode(
            {
                "sub": "es256-user-1",
                "aud": "authenticated",
                "iss": f"{supabase_url}/auth/v1",
                "exp": int(time.time()) + 300,
            },
            private_key,
            algorithm="ES256",
            headers={"kid": "key-1"},
        )
        user = verifier.verify_token(token)
        assert user.user_id == "es256-user-1"


def test_supabase_storage_backend_crud_and_secret_redaction() -> None:
    stored: dict[str, bytes] = {}
    service_secret = "super-secret-service-role-key"

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == f"Bearer {service_secret}"
        path = request.url.path
        if request.method == "POST" and path.startswith("/storage/v1/object/resumes/"):
            key = path.removeprefix("/storage/v1/object/resumes/")
            stored[key] = request.content
            return httpx.Response(200, json={"Key": key})
        if request.method == "GET" and path.startswith("/storage/v1/object/authenticated/resumes/"):
            key = path.removeprefix("/storage/v1/object/authenticated/resumes/")
            if key not in stored:
                return httpx.Response(404, json={"error": "not found"})
            return httpx.Response(200, content=stored[key])
        if request.method == "DELETE" and path.startswith("/storage/v1/object/resumes/"):
            key = path.removeprefix("/storage/v1/object/resumes/")
            stored.pop(key, None)
            return httpx.Response(200, json={})
        return httpx.Response(500)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        backend = SupabaseStorageBackend(
            supabase_url="https://demo.supabase.co",
            service_role_key=service_secret,
            bucket="resumes",
            client=client,
        )
        backend.save("user-1/abc.pdf", b"%PDF-demo", "application/pdf")
        assert backend.read("user-1/abc.pdf") == b"%PDF-demo"
        backend.delete("user-1/abc.pdf")
        with pytest.raises(StoredFileNotFoundError):
            backend.read("user-1/abc.pdf")

    def failing_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="internal failure")

    with httpx.Client(transport=httpx.MockTransport(failing_handler)) as fail_client:
        failing_backend = SupabaseStorageBackend(
            supabase_url="https://demo.supabase.co",
            service_role_key=service_secret,
            bucket="resumes",
            client=fail_client,
        )
        with pytest.raises(StorageError) as exc_info:
            failing_backend.save("user-1/abc.pdf", b"%PDF-demo", "application/pdf")
        assert service_secret not in str(exc_info.value)


def test_supabase_setup_sql_denies_direct_client_access_and_preserves_backend() -> None:
    sql_path = BACKEND_DIR / "supabase_setup.sql"
    raw_sql = sql_path.read_text(encoding="utf-8")
    executable_sql = "\n".join(
        line for line in raw_sql.splitlines() if not line.lstrip().startswith("--")
    )
    normalized = " ".join(executable_sql.lower().split())

    required_tables = [
        "public.alembic_version",
        "public.candidate_profiles",
        "public.resume_documents",
        "public.jobs",
        "public.saved_jobs",
    ]
    for table in required_tables:
        assert f"alter table if exists {table} enable row level security;" in normalized
        assert f"'{table}'" in normalized

    # Zero client RLS policies and zero SQL GRANTs may be created.
    assert "create policy" not in normalized
    assert re.search(r"\bgrant\b", normalized) is None

    # All legacy client table and Storage policies must be dropped idempotently.
    dropped_policies = [
        ("candidate_profiles_owner_select", "public.candidate_profiles"),
        ("candidate_profiles_owner_insert", "public.candidate_profiles"),
        ("candidate_profiles_owner_update", "public.candidate_profiles"),
        ("candidate_profiles_owner_delete", "public.candidate_profiles"),
        ("resume_documents_owner_select", "public.resume_documents"),
        ("resume_documents_owner_insert", "public.resume_documents"),
        ("resume_documents_owner_delete", "public.resume_documents"),
        ("saved_jobs_owner_select", "public.saved_jobs"),
        ("saved_jobs_owner_insert", "public.saved_jobs"),
        ("saved_jobs_owner_delete", "public.saved_jobs"),
        ("jobs_authenticated_read", "public.jobs"),
        ("resumes_bucket_owner_select", "storage.objects"),
        ("resumes_bucket_owner_insert", "storage.objects"),
        ("resumes_bucket_owner_delete", "storage.objects"),
    ]
    for policy_name, target in dropped_policies:
        assert f"drop policy if exists {policy_name} on {target};" in normalized

    # Client privileges are revoked only on the 5 public app/migration tables,
    # never revoking/altering storage.objects, postgres, service_role, or auth.*.
    assert "revoke all on table %s from anon, authenticated" in normalized
    assert "alter table storage.objects" not in normalized
    assert "revoke all on table storage.objects" not in normalized
    assert re.search(r"revoke\b[^;]*(postgres|service_role)", normalized) is None
    assert "from auth" not in normalized and "on auth." not in normalized

    # Read-only post-setup verification queries inspect RLS, privileges, policies, and bucket.
    assert "c.relrowsecurity as rls_enabled" in normalized
    assert "has_table_privilege(r.oid, c.oid, 'select')" in normalized
    assert "r.rolname in ('anon', 'authenticated', 'postgres', 'service_role')" in normalized
    assert "from pg_catalog.pg_policies" in normalized
    assert "from storage.buckets where id = 'resumes'" in normalized

    # Private 'resumes' bucket settings stay intact for backend service_role use.
    assert "'resumes', 'resumes', false, 5242880" in normalized
    assert "'application/pdf'" in normalized
    assert "'application/vnd.openxmlformats-officedocument.wordprocessingml.document'" in normalized
