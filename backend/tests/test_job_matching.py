from datetime import date
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import inspect, select
from sqlalchemy.orm import sessionmaker

from alembic import command
from app.core.config import BACKEND_DIR
from app.core.database import Base, create_engine_from_url
from app.models import CandidateProfile, Job, SavedJob
from app.services.job_seed import seed_curated_jobs
from app.services.job_seed_data import CURATED_JOBS
from app.services.matching import (
    estimate_experience_years,
    evaluate_job_match,
    normalize_skill,
)


def test_curated_dataset_integrity_and_idempotent_seeding(tmp_path: Path) -> None:
    assert 30 <= len(CURATED_JOBS) <= 50
    external_ids = [item["external_id"] for item in CURATED_JOBS]
    assert len(external_ids) == len(set(external_ids))

    for item in CURATED_JOBS:
        assert item["external_apply_url"].startswith("https://")
        assert item["source_url"].startswith("https://")
        assert item["verification_status"] in {"verified", "unverified", "demo"}
        if item["verification_status"] == "verified":
            assert item["verified_at"] is not None
        else:
            assert item["verified_at"] is None
        assert len(item["required_skills"]) >= 1

    db_path = tmp_path / "seed_test.db"
    engine = create_engine_from_url(f"sqlite:///{db_path.as_posix()}")
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    try:
        with session_local() as db:
            first = seed_curated_jobs(db)
            assert first.inserted == len(CURATED_JOBS)
            assert first.updated == 0

            sample_job = db.scalar(select(Job).order_by(Job.id.asc()))
            assert sample_job is not None
            saved = SavedJob(owner_id="user-1", job_id=sample_job.id)
            db.add(saved)
            db.commit()

            second = seed_curated_jobs(db)
            assert second.inserted == 0
            assert second.updated == len(CURATED_JOBS)
            # Re-seeding preserves existing SavedJob bookmarks and Job IDs.
            saved_rows = db.scalars(select(SavedJob)).all()
            assert len(saved_rows) == 1
            assert saved_rows[0].job_id == sample_job.id
    finally:
        engine.dispose()


def test_alembic_upgrade_creates_jobs_and_saved_jobs_tables(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db_path = tmp_path / "alembic_jobs.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path.as_posix()}")

    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        alembic_cfg = Config(str(BACKEND_DIR / "alembic.ini"))
        alembic_cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
        command.upgrade(alembic_cfg, "head")

        engine = create_engine_from_url(f"sqlite:///{db_path.as_posix()}")
        try:
            tables = set(inspect(engine).get_table_names())
            assert {
                "resume_documents",
                "candidate_profiles",
                "jobs",
                "saved_jobs",
                "alembic_version",
            }.issubset(tables)
        finally:
            engine.dispose()
    finally:
        get_settings.cache_clear()


def test_skill_normalization_and_overlapping_experience_estimation() -> None:
    assert normalize_skill("  JS ") == "javascript"
    assert normalize_skill("Postgres") == "postgresql"
    assert normalize_skill("k8s") == "kubernetes"
    assert normalize_skill("NextJS") == "next.js"

    years, had_unparsed = estimate_experience_years(
        [
            {"organization": "Acme", "role": "Backend Engineer", "dates": "Jan 2022 - Dec 2023"},
            {"organization": "Beta", "role": "Intern", "dates": "Jun 2023 - Aug 2023"},
        ],
        reference_date=date(2026, 12, 3),
    )
    # Overlapping summer internship inside 2022-2023 must not double count: 24 months = 2.0 yrs.
    assert years == 2.0
    assert had_unparsed is False


def test_deterministic_matching_without_and_with_profile() -> None:
    job = Job(
        id=1,
        external_id="demo-backend",
        title="Backend Software Engineer",
        company="DemoCo",
        location="Remote",
        work_mode="remote",
        employment_type="full_time",
        role_category="backend",
        experience_level="mid",
        min_experience_years=2,
        max_experience_years=5,
        summary="Build APIs.",
        description="Build FastAPI and PostgreSQL APIs.",
        required_skills=["Python", "PostgreSQL", "REST APIs", "Docker"],
        preferred_skills=["FastAPI", "Kubernetes"],
        external_apply_url="https://example.com/careers",
        source_url="https://example.com/careers",
        verification_status="demo",
        verified_at=None,
    )

    no_profile_result = evaluate_job_match(job, None)
    assert no_profile_result.profile_available is False
    assert no_profile_result.match_score is None
    assert no_profile_result.matched_skills == []
    assert no_profile_result.missing_skills == ["Python", "PostgreSQL", "REST APIs", "Docker"]

    profile = CandidateProfile(
        owner_id="user-1",
        summary="Backend engineer building Python REST APIs and PostgreSQL services.",
        skills=["py", "Postgres", "REST API"],
        projects=[{"name": "Cluster Tool", "description": "API", "technologies": ["k8s"]}],
        experience=[
            {
                "organization": "Acme",
                "role": "Backend Engineer",
                "dates": "Jan 2024 - Present",
                "description": "Built FastAPI backend APIs.",
            }
        ],
    )

    first = evaluate_job_match(job, profile, reference_date=date(2026, 12, 3))
    second = evaluate_job_match(job, profile, reference_date=date(2026, 12, 3))
    assert first == second
    assert first.profile_available is True
    assert first.matched_skills == ["Python", "PostgreSQL", "REST APIs"]
    assert first.missing_skills == ["Docker"]
    assert first.matched_preferred_skills == ["Kubernetes"]
    assert first.breakdown is not None
    expected_total = (
        first.breakdown.required_skills_score
        + first.breakdown.preferred_skills_score
        + first.breakdown.experience_score
        + first.breakdown.role_relevance_score
    )
    assert first.match_score == expected_total
    assert 60 <= (first.match_score or 0) <= 95
    assert any("Missing required skills: Docker." in line for line in first.explanation)


def test_experience_alignment_across_entry_and_mid_levels_with_zero_experience() -> None:
    entry_job = Job(
        id=2,
        external_id="entry-role",
        title="Backend Engineering Intern",
        company="DemoCo",
        location="Remote",
        work_mode="remote",
        employment_type="internship",
        role_category="backend",
        experience_level="internship",
        min_experience_years=0,
        max_experience_years=1,
        summary="Entry role.",
        description="Learn Python and SQL APIs.",
        required_skills=["Python", "SQL"],
        preferred_skills=[],
        external_apply_url="https://example.com/careers",
        source_url="https://example.com/careers",
        verification_status="demo",
        verified_at=None,
    )
    mid_job = Job(
        id=3,
        external_id="mid-role",
        title="Backend Software Engineer",
        company="DemoCo",
        location="Remote",
        work_mode="remote",
        employment_type="full_time",
        role_category="backend",
        experience_level="mid",
        min_experience_years=2,
        max_experience_years=5,
        summary="Mid role.",
        description="Build Python and SQL APIs.",
        required_skills=["Python", "SQL"],
        preferred_skills=[],
        external_apply_url="https://example.com/careers",
        source_url="https://example.com/careers",
        verification_status="demo",
        verified_at=None,
    )
    fresher_profile = CandidateProfile(
        owner_id="user-fresher",
        summary="Student learning Python and SQL backend APIs.",
        skills=["Python", "SQL"],
        experience=[],
    )

    entry_match = evaluate_job_match(entry_job, fresher_profile, reference_date=date(2026, 12, 3))
    assert entry_match.estimated_experience_years == 0.0
    assert entry_match.breakdown is not None
    assert entry_match.breakdown.experience_score == 15
    assert any("0+ years of experience required" in line for line in entry_match.explanation)

    mid_match = evaluate_job_match(mid_job, fresher_profile, reference_date=date(2026, 12, 3))
    assert mid_match.estimated_experience_years == 0.0
    assert mid_match.breakdown is not None
    assert mid_match.breakdown.experience_score == 0
    assert any("No dated work experience listed yet" in line for line in mid_match.explanation)

    one_year_profile = CandidateProfile(
        owner_id="user-1yr",
        summary="Backend engineer.",
        skills=["Python", "SQL"],
        experience=[{"organization": "Co", "role": "Intern", "dates": "Jan 2025 - Dec 2025"}],
    )
    partial_match = evaluate_job_match(mid_job, one_year_profile, reference_date=date(2026, 12, 3))
    assert partial_match.estimated_experience_years == 1.0
    assert partial_match.breakdown is not None
    assert partial_match.breakdown.experience_score == 8
