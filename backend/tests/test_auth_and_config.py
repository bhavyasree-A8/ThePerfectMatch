import json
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
from app.core.config import Settings, resolve_database_url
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
