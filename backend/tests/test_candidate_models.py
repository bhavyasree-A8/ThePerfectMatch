import io
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from alembic import command
from app.core.config import BACKEND_DIR, Settings
from app.core.database import Base, create_engine_from_url
from app.models import CandidateProfile, ResumeDocument


def test_settings_resolve_relative_upload_dir_to_backend_dir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    settings = Settings(upload_dir=Path("custom_uploads"))

    assert settings.upload_dir == (BACKEND_DIR / "custom_uploads").resolve()


def test_resume_document_enforces_unique_sha256_and_links_to_profile(tmp_path: Path) -> None:
    db_path = tmp_path / "models.db"
    engine = create_engine_from_url(f"sqlite:///{db_path.as_posix()}")
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    try:
        with session_local() as db:
            resume = ResumeDocument(
                owner_id="user-1",
                original_filename="resume.pdf",
                file_extension="pdf",
                mime_type="application/pdf",
                file_size_bytes=1234,
                sha256_hash="a" * 64,
                storage_path="user-1/abcd.pdf",
                raw_text="Jane Doe\nPython",
                extraction_status="success",
                extraction_warnings=[],
            )
            db.add(resume)
            db.commit()
            db.refresh(resume)

            profile = CandidateProfile(
                owner_id="user-1",
                full_name=None,
                email="jane@example.com",
                phone=None,
                skills=["Python"],
                active_resume_id=resume.id,
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)

            assert profile.id is not None
            assert profile.owner_id == "user-1"
            assert profile.full_name is None
            assert profile.active_resume is not None
            assert profile.active_resume.sha256_hash == "a" * 64

            # Same user + same hash violates composite (owner_id, sha256_hash)
            duplicate_same_user = ResumeDocument(
                owner_id="user-1",
                original_filename="resume-copy.pdf",
                file_extension="pdf",
                mime_type="application/pdf",
                file_size_bytes=1234,
                sha256_hash="a" * 64,
                storage_path="user-1/efgh.pdf",
                raw_text="Jane Doe\nPython",
                extraction_status="success",
                extraction_warnings=[],
            )
            db.add(duplicate_same_user)
            with pytest.raises(IntegrityError):
                db.commit()
            db.rollback()

            # Different user + same hash is allowed
            other_user_resume = ResumeDocument(
                owner_id="user-2",
                original_filename="resume.pdf",
                file_extension="pdf",
                mime_type="application/pdf",
                file_size_bytes=1234,
                sha256_hash="a" * 64,
                storage_path="user-2/abcd.pdf",
                raw_text="Jane Doe\nPython",
                extraction_status="success",
                extraction_warnings=[],
            )
            db.add(other_user_resume)
            db.commit()
            assert other_user_resume.id != resume.id
    finally:
        engine.dispose()


def test_alembic_upgrade_creates_expected_tables(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db_path = tmp_path / "alembic_test.db"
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
            assert {"resume_documents", "candidate_profiles", "alembic_version"}.issubset(tables)
        finally:
            engine.dispose()
    finally:
        get_settings.cache_clear()


def test_alembic_handles_percent_encoded_database_url(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Exercise both online SQLite and offline PostgreSQL URLs containing percent-encoded bytes.
    sqlite_db_path = tmp_path / "alembic%24test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{sqlite_db_path.as_posix()}")

    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        alembic_cfg = Config(str(BACKEND_DIR / "alembic.ini"))
        alembic_cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
        command.upgrade(alembic_cfg, "head")
        assert alembic_cfg.get_main_option("sqlalchemy.url") == (
            f"sqlite:///{sqlite_db_path.as_posix()}"
        )
        # SQLAlchemy unquotes %24 -> $ when opening the SQLite file on disk.
        assert (tmp_path / "alembic$test.db").exists()

        monkeypatch.setenv(
            "DATABASE_URL",
            "postgresql://postgres.demo:synthetic%24pass%2Fword@localhost:5432/postgres",
        )
        get_settings.cache_clear()

        sql_buffer = io.StringIO()
        pg_cfg = Config(str(BACKEND_DIR / "alembic.ini"), output_buffer=sql_buffer)
        pg_cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
        command.upgrade(pg_cfg, "head", sql=True)

        assert pg_cfg.get_main_option("sqlalchemy.url") == (
            "postgresql+psycopg://postgres.demo:synthetic%24pass%2Fword@localhost:5432/postgres"
        )
        assert "CREATE TABLE candidate_profiles" in sql_buffer.getvalue()
    finally:
        get_settings.cache_clear()
