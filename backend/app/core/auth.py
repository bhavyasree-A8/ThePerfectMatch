import time
from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated, Any

import httpx
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWK

from app.core.config import Settings, get_settings

_bearer_scheme = HTTPBearer(auto_error=False)
_JWKS_CACHE_TTL_SECONDS = 300.0


@dataclass(frozen=True)
class AuthenticatedUser:
    """Verified user identity extracted from Supabase Auth JWT or local dev context."""

    user_id: str
    email: str | None = None


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


class SupabaseJWTVerifier:
    """Verifies Supabase Auth JWTs via JWKS (ES256/RS256) and/or HS256 secret."""

    def __init__(
        self,
        *,
        supabase_url: str | None,
        jwt_secret: str | None,
        audience: str = "authenticated",
        http_client: httpx.Client | None = None,
    ) -> None:
        self.supabase_url = supabase_url.rstrip("/") if supabase_url else None
        self._jwt_secret = jwt_secret
        self.audience = audience
        self._http_client = http_client
        self._jwks_by_kid: dict[str, Any] = {}
        self._jwks_fetched_at: float = 0.0

    def _fetch_jwks(self) -> dict[str, Any]:
        if not self.supabase_url:
            return {}
        jwks_url = f"{self.supabase_url}/auth/v1/.well-known/jwks.json"
        try:
            if self._http_client is not None:
                response = self._http_client.get(jwks_url)
            else:
                with httpx.Client(timeout=10.0) as client:
                    response = client.get(jwks_url)
        except httpx.HTTPError as exc:
            raise _unauthorized("Authentication service unavailable.") from exc

        if response.status_code != 200:
            raise _unauthorized("Authentication service unavailable.")

        payload = response.json()
        keys = payload.get("keys", [])
        mapped: dict[str, Any] = {}
        for jwk_dict in keys:
            kid = jwk_dict.get("kid")
            if kid:
                mapped[kid] = PyJWK.from_dict(jwk_dict).key
        self._jwks_by_kid = mapped
        self._jwks_fetched_at = time.monotonic()
        return mapped

    def _get_signing_key(self, kid: str | None) -> Any:
        if not kid or not self.supabase_url:
            return None
        now = time.monotonic()
        if not self._jwks_by_kid or (now - self._jwks_fetched_at) > _JWKS_CACHE_TTL_SECONDS:
            self._fetch_jwks()
        key = self._jwks_by_kid.get(kid)
        if key is None:
            # Refresh once in case Supabase rotated signing keys.
            self._fetch_jwks()
            key = self._jwks_by_kid.get(kid)
        return key

    def verify_token(self, token: str) -> AuthenticatedUser:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.InvalidTokenError as exc:
            raise _unauthorized("Invalid authentication token.") from exc

        alg = str(header.get("alg", "")).upper()
        issuer = f"{self.supabase_url}/auth/v1" if self.supabase_url else None
        decode_kwargs: dict[str, Any] = {
            "audience": self.audience,
            "options": {"require": ["sub", "exp"]},
        }
        if issuer:
            decode_kwargs["issuer"] = issuer

        try:
            if alg == "HS256":
                if not self._jwt_secret:
                    raise _unauthorized("Invalid authentication token.")
                claims = jwt.decode(
                    token,
                    self._jwt_secret,
                    algorithms=["HS256"],
                    **decode_kwargs,
                )
            elif alg in {"ES256", "RS256"}:
                signing_key = self._get_signing_key(header.get("kid"))
                if signing_key is None:
                    raise _unauthorized("Invalid authentication token.")
                claims = jwt.decode(
                    token,
                    signing_key,
                    algorithms=[alg],
                    **decode_kwargs,
                )
            else:
                raise _unauthorized("Unsupported authentication token algorithm.")
        except HTTPException:
            raise
        except jwt.ExpiredSignatureError as exc:
            raise _unauthorized("Authentication token has expired.") from exc
        except jwt.InvalidTokenError as exc:
            raise _unauthorized("Invalid authentication token.") from exc

        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject.strip():
            raise _unauthorized("Invalid authentication token subject.")

        email = claims.get("email")
        return AuthenticatedUser(
            user_id=subject.strip(),
            email=email if isinstance(email, str) else None,
        )


@lru_cache
def _get_cached_verifier(
    supabase_url: str | None,
    jwt_secret: str | None,
    audience: str,
) -> SupabaseJWTVerifier:
    return SupabaseJWTVerifier(
        supabase_url=supabase_url,
        jwt_secret=jwt_secret,
        audience=audience,
    )


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthenticatedUser:
    """Resolve and verify the current authenticated user for protected endpoints."""
    if settings.auth_mode == "local_dev":
        if settings.app_env.strip().lower() == "production":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Invalid production authentication configuration.",
            )
        return AuthenticatedUser(user_id=settings.local_dev_user_id)

    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise _unauthorized("Authentication credentials were not provided.")

    secret = (
        settings.supabase_jwt_secret.get_secret_value()
        if settings.supabase_jwt_secret is not None
        else None
    )
    verifier = _get_cached_verifier(
        settings.supabase_url,
        secret,
        settings.supabase_jwt_audience,
    )
    return verifier.verify_token(credentials.credentials)
