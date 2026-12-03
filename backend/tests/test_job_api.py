import time
from collections.abc import Generator
from pathlib import Path

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.core.database import Base, create_engine_from_url, get_db
from app.main import create_app
from app.services.job_seed import seed_curated_jobs


def _make_hs256_token(user_id: str, secret: str, supabase_url: str) -> str:
    return jwt.encode(
        {
            "sub": user_id,
            "aud": "authenticated",
            "iss": f"{supabase_url}/auth/v1",
            "exp": int(time.time()) + 300,
        },
        secret,
        algorithm="HS256",
    )


@pytest.fixture
def seeded_client(client: TestClient) -> TestClient:
    db_gen = client.app.dependency_overrides[get_db]()
    db = next(db_gen)
    try:
        seed_curated_jobs(db)
    finally:
        db.close()
    return client


@pytest.fixture
def supabase_jobs_client(tmp_path: Path) -> Generator[tuple[TestClient, str, str]]:
    secret = "job-api-integration-secret-32-bytes!!"
    supabase_url = "https://demo.supabase.co"
    db_path = tmp_path / "jobs_auth.db"

    settings = Settings(
        app_env="development",
        database_url=f"sqlite:///{db_path.as_posix()}",
        upload_dir=tmp_path / "uploads",
        auth_mode="supabase",
        supabase_url=supabase_url,
        supabase_jwt_secret=secret,
        storage_backend="local",
        ai_provider="mock",
    )
    engine = create_engine_from_url(settings.database_url)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    with session_local() as db:
        seed_curated_jobs(db)

    def override_get_db() -> Generator[Session]:
        db = session_local()
        try:
            yield db
        finally:
            db.close()

    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client, secret, supabase_url
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_list_jobs_without_profile_and_get_detail(seeded_client: TestClient) -> None:
    resp = seeded_client.get("/api/jobs?page=1&page_size=10")
    assert resp.status_code == 200
    payload = resp.json()

    assert payload["total"] == 40
    assert payload["page"] == 1
    assert payload["page_size"] == 10
    assert payload["total_pages"] == 4
    assert payload["profile_available"] is False
    assert len(payload["items"]) == 10
    assert "Stripe" in payload["available_filters"]["companies"]

    first_job = payload["items"][0]
    assert first_job["verification_status"] == "demo"
    assert first_job["verified_at"] is None
    assert first_job["match"]["profile_available"] is False
    assert first_job["match"]["match_score"] is None

    detail_resp = seeded_client.get(f"/api/jobs/{first_job['id']}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["description"]
    assert detail["source_url"].startswith("https://")

    missing_resp = seeded_client.get("/api/jobs/999999")
    assert missing_resp.status_code == 404


def test_list_jobs_filters_pagination_and_match_sorting(seeded_client: TestClient) -> None:
    put_resp = seeded_client.put(
        "/api/profile",
        json={
            "full_name": "Jordan Lee",
            "summary": "Backend Python engineer focused on PostgreSQL and FastAPI REST APIs.",
            "skills": ["Python", "PostgreSQL", "FastAPI", "Docker", "REST APIs", "JWT"],
            "experience": [
                {
                    "organization": "CloudApp",
                    "role": "Backend Software Engineer",
                    "dates": "Jan 2023 - Present",
                    "description": "Built FastAPI services and PostgreSQL schemas.",
                }
            ],
        },
    )
    assert put_resp.status_code == 200

    # Ranked by match score descending by default
    ranked_resp = seeded_client.get("/api/jobs?page=1&page_size=10&sort_by=match_score")
    assert ranked_resp.status_code == 200
    ranked = ranked_resp.json()
    assert ranked["profile_available"] is True
    scores = [item["match"]["match_score"] for item in ranked["items"]]
    assert all(isinstance(score, int) for score in scores)
    assert scores == sorted(scores, reverse=True)
    # Supabase backend Python platform role should rank very highly for this exact stack
    top_external_ids = [item["external_id"] for item in ranked["items"][:5]]
    assert "supabase-backend-python-platform" in top_external_ids

    # Skill alias filter + work_mode filter
    filtered_resp = seeded_client.get("/api/jobs?work_mode=remote&skill=ts,react")
    assert filtered_resp.status_code == 200
    filtered = filtered_resp.json()
    assert filtered["total"] >= 1
    for item in filtered["items"]:
        assert item["work_mode"] == "remote"
        combined_skills = {
            s.lower() for s in [*item["required_skills"], *item["preferred_skills"]]
        }
        assert "typescript" in combined_skills
        assert "react" in combined_skills

    # Company, location, role, experience_level, and search query filters
    company_resp = seeded_client.get("/api/jobs?company=Stripe&experience_level=mid")
    assert company_resp.status_code == 200
    assert company_resp.json()["total"] == 1
    assert company_resp.json()["items"][0]["company"] == "Stripe"

    intern_resp = seeded_client.get("/api/jobs?experience_level=internship&role=frontend")
    assert intern_resp.status_code == 200
    assert intern_resp.json()["total"] >= 1
    assert all(
        item["experience_level"] == "internship" for item in intern_resp.json()["items"]
    )

    q_resp = seeded_client.get("/api/jobs?q=observability")
    assert q_resp.status_code == 200
    assert q_resp.json()["total"] >= 1


def test_saved_jobs_lifecycle_and_owner_isolation(
    supabase_jobs_client: tuple[TestClient, str, str],
) -> None:
    test_client, secret, supabase_url = supabase_jobs_client

    # Unauthorized calls fail closed
    assert test_client.get("/api/jobs").status_code == 401
    assert test_client.get("/api/jobs/saved").status_code == 401
    assert test_client.post("/api/jobs/1/save").status_code == 401
    assert test_client.delete("/api/jobs/1/save").status_code == 401

    headers_a = {"Authorization": f"Bearer {_make_hs256_token('user-a', secret, supabase_url)}"}
    headers_b = {"Authorization": f"Bearer {_make_hs256_token('user-b', secret, supabase_url)}"}

    jobs_a = test_client.get("/api/jobs", headers=headers_a).json()
    target_id = jobs_a["items"][0]["id"]

    # User A saves job (idempotent)
    save_resp = test_client.post(f"/api/jobs/{target_id}/save", headers=headers_a)
    assert save_resp.status_code == 200
    assert save_resp.json()["is_saved"] is True

    save_again = test_client.post(f"/api/jobs/{target_id}/save", headers=headers_a)
    assert save_again.status_code == 200
    assert save_again.json()["is_saved"] is True

    saved_a = test_client.get("/api/jobs/saved", headers=headers_a).json()
    assert saved_a["total"] == 1
    assert saved_a["items"][0]["id"] == target_id
    assert saved_a["items"][0]["is_saved"] is True

    saved_only_a = test_client.get("/api/jobs?saved_only=true", headers=headers_a).json()
    assert saved_only_a["total"] == 1

    # User B must not see User A's saved jobs or delete User A's bookmark
    saved_b = test_client.get("/api/jobs/saved", headers=headers_b).json()
    assert saved_b["total"] == 0
    detail_b = test_client.get(f"/api/jobs/{target_id}", headers=headers_b).json()
    assert detail_b["is_saved"] is False

    delete_b = test_client.delete(f"/api/jobs/{target_id}/save", headers=headers_b)
    assert delete_b.status_code == 200
    assert delete_b.json()["is_saved"] is False

    # User A still has the bookmark
    assert test_client.get("/api/jobs/saved", headers=headers_a).json()["total"] == 1

    # User A unsaves cleanly
    delete_a = test_client.delete(f"/api/jobs/{target_id}/save", headers=headers_a)
    assert delete_a.status_code == 200
    assert delete_a.json()["is_saved"] is False
    assert test_client.get("/api/jobs/saved", headers=headers_a).json()["total"] == 0

    # Nonexistent job save/unsave returns 404
    assert test_client.post("/api/jobs/999999/save", headers=headers_a).status_code == 404
    assert test_client.delete("/api/jobs/999999/save", headers=headers_a).status_code == 404
