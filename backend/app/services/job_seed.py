from dataclasses import dataclass
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_session_factory
from app.models.job import Job
from app.services.job_seed_data import CURATED_JOBS, CuratedJobSeed


@dataclass(frozen=True)
class SeedResult:
    """Summary of an idempotent curated job seeding run."""

    inserted: int
    updated: int
    total: int


def _parse_verified_at(raw_value: str | None) -> date | None:
    if not raw_value:
        return None
    return date.fromisoformat(raw_value)


def _apply_seed_fields(job: Job, item: CuratedJobSeed) -> None:
    job.title = item["title"]
    job.company = item["company"]
    job.location = item["location"]
    job.work_mode = item["work_mode"]
    job.employment_type = item["employment_type"]
    job.role_category = item["role_category"]
    job.experience_level = item["experience_level"]
    job.min_experience_years = item["min_experience_years"]
    job.max_experience_years = item["max_experience_years"]
    job.summary = item["summary"]
    job.description = item["description"]
    job.required_skills = list(item["required_skills"])
    job.preferred_skills = list(item["preferred_skills"])
    job.external_apply_url = item["external_apply_url"]
    job.source_url = item["source_url"]
    job.verification_status = item["verification_status"]
    job.verified_at = _parse_verified_at(item["verified_at"])
    job.verification_notes = item["verification_notes"]
    job.is_active = True


def seed_curated_jobs(
    db: Session,
    items: list[CuratedJobSeed] | None = None,
) -> SeedResult:
    """Idempotently insert or refresh curated job listings without deleting user data."""
    dataset = CURATED_JOBS if items is None else items
    existing_by_ext_id = {
        job.external_id: job for job in db.scalars(select(Job)).all()
    }

    inserted = 0
    updated = 0
    for item in dataset:
        existing = existing_by_ext_id.get(item["external_id"])
        if existing is None:
            job = Job(external_id=item["external_id"])
            _apply_seed_fields(job, item)
            db.add(job)
            inserted += 1
        else:
            _apply_seed_fields(existing, item)
            updated += 1

    db.commit()
    return SeedResult(inserted=inserted, updated=updated, total=len(dataset))


def main() -> None:
    """CLI entrypoint to seed curated jobs into the configured database."""
    session_factory = get_session_factory()
    with session_factory() as db:
        result = seed_curated_jobs(db)
        print(
            f"Seeded curated jobs: inserted={result.inserted}, "
            f"updated={result.updated}, total={result.total}"
        )


if __name__ == "__main__":
    main()
