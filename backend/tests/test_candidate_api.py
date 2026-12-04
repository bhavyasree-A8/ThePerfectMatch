import io
import time
from collections.abc import Generator
from pathlib import Path

import jwt
import pytest
from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.core.database import Base, create_engine_from_url, get_db
from app.main import create_app
from app.models import CandidateProfile, ResumeDocument
from app.services.storage import LocalStorageBackend, StorageError


def _escape_pdf_string(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_pdf_bytes(lines: list[str]) -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    if lines:
        font_dict = DictionaryObject(
            {
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }
        )
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_dict})}
        )
        commands = ["BT", "/F1 12 Tf", "72 720 Td"]
        for idx, line in enumerate(lines):
            if idx > 0:
                commands.append("0 -18 Td")
            commands.append(f"({_escape_pdf_string(line)}) Tj")
        commands.append("ET")
        stream = DecodedStreamObject()
        stream.set_data("\n".join(commands).encode("latin-1"))
        page[NameObject("/Contents")] = writer._add_object(stream)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def _build_docx_bytes(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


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
def supabase_auth_client(tmp_path: Path) -> Generator[tuple[TestClient, str, str, Path]]:
    secret = "integration-test-jwt-secret-32-bytes!!"
    supabase_url = "https://demo.supabase.co"
    upload_dir = tmp_path / "uploads"
    db_path = tmp_path / "auth_api.db"

    settings = Settings(
        app_env="development",
        database_url=f"sqlite:///{db_path.as_posix()}",
        upload_dir=upload_dir,
        auth_mode="supabase",
        supabase_url=supabase_url,
        supabase_jwt_secret=secret,
        storage_backend="local",
        ai_provider="mock",
    )
    engine = create_engine_from_url(settings.database_url)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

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
            yield test_client, secret, supabase_url, upload_dir
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_upload_parse_persist_and_download_pdf_and_docx(
    client: TestClient,
    test_settings: Settings,
) -> None:
    pdf_bytes = _build_pdf_bytes(
        [
            "Jane Doe",
            "jane@example.com | +1 415 555 0192",
            "Skills: Python, FastAPI, SQLite",
        ]
    )
    resp = client.post(
        "/api/resumes/upload",
        files={"file": ("jane_cv.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 201
    data = resp.json()

    assert data["profile_created"] is True
    assert data["is_duplicate"] is False
    assert data["parsed_profile"]["full_name"] == "Jane Doe"
    assert data["parsed_profile"]["email"] == "jane@example.com"
    assert data["parsed_profile"]["skills"] == ["Python", "FastAPI", "SQLite"]
    assert data["saved_profile"]["full_name"] == "Jane Doe"
    assert data["saved_profile"]["active_resume_id"] == data["resume"]["id"]
    assert "Jane Doe" in data["resume"]["raw_text"]

    resume_id = data["resume"]["id"]
    meta_resp = client.get(f"/api/resumes/{resume_id}")
    assert meta_resp.status_code == 200
    assert meta_resp.json()["original_filename"] == "jane_cv.pdf"
    assert "storage_path" not in meta_resp.json()

    file_resp = client.get(f"/api/resumes/{resume_id}/file")
    assert file_resp.status_code == 200
    assert file_resp.content == pdf_bytes
    assert "attachment;" in file_resp.headers["content-disposition"]
    assert file_resp.headers["x-content-type-options"] == "nosniff"

    # Also verify DOCX upload works and preserves saved profile edits
    docx_bytes = _build_docx_bytes(
        [
            "Jane Updated",
            "jane.updated@example.com",
            "Skills: TypeScript, Next.js",
        ]
    )
    docx_resp = client.post(
        "/api/resumes/upload",
        files={
            "file": (
                "jane_v2.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert docx_resp.status_code == 201
    docx_data = docx_resp.json()
    assert docx_data["profile_created"] is False
    assert docx_data["parsed_profile"]["full_name"] == "Jane Updated"
    # Existing saved profile must NOT be silently overwritten
    assert docx_data["saved_profile"]["full_name"] == "Jane Doe"

    stored_files = list(test_settings.upload_dir.rglob("*"))
    assert sum(1 for p in stored_files if p.is_file()) == 2


def test_duplicate_upload_reuses_record_and_manual_edits_are_preserved(
    client: TestClient,
    test_settings: Settings,
) -> None:
    pdf_bytes = _build_pdf_bytes(["Alex Rivera", "alex@example.com", "Skills: Python, Docker"])
    first = client.post(
        "/api/resumes/upload",
        files={"file": ("alex.pdf", pdf_bytes, "application/pdf")},
    )
    assert first.status_code == 201
    first_id = first.json()["resume"]["id"]

    # Edit profile manually via PUT /api/profile
    put_resp = client.put(
        "/api/profile",
        json={
            "full_name": "Alex M. Rivera",
            "email": "alex@example.com",
            "phone": "+1 415 555 0100",
            "summary": "Backend specialist",
            "skills": ["Python", "Docker", "PostgreSQL"],
            "education": [],
            "experience": [],
            "projects": [],
            "achievements": ["AWS Certified"],
            "active_resume_id": first_id,
        },
    )
    assert put_resp.status_code == 200
    assert put_resp.json()["full_name"] == "Alex M. Rivera"
    assert put_resp.json()["skills"] == ["Python", "Docker", "PostgreSQL"]

    # Re-uploading identical bytes detects duplicate and preserves manual edits
    second = client.post(
        "/api/resumes/upload",
        files={"file": ("alex-reupload.pdf", pdf_bytes, "application/pdf")},
    )
    assert second.status_code == 201
    second_data = second.json()
    assert second_data["is_duplicate"] is True
    assert second_data["profile_created"] is False
    assert second_data["resume"]["id"] == first_id
    assert second_data["saved_profile"]["full_name"] == "Alex M. Rivera"

    stored_files = [p for p in test_settings.upload_dir.rglob("*") if p.is_file()]
    assert len(stored_files) == 1

    get_resp = client.get("/api/profile")
    assert get_resp.status_code == 200
    assert get_resp.json()["full_name"] == "Alex M. Rivera"
    assert get_resp.json()["active_resume"]["id"] == first_id


def test_invalid_uploads_return_proper_errors_and_leave_no_stored_files(
    client: TestClient,
    test_settings: Settings,
) -> None:
    empty_resp = client.post(
        "/api/resumes/upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert empty_resp.status_code == 400

    txt_resp = client.post(
        "/api/resumes/upload",
        files={"file": ("resume.txt", b"Plain text resume", "text/plain")},
    )
    assert txt_resp.status_code == 415

    spoof_resp = client.post(
        "/api/resumes/upload",
        files={"file": ("fake.pdf", b"Not a PDF header", "application/pdf")},
    )
    assert spoof_resp.status_code == 415

    corrupt_resp = client.post(
        "/api/resumes/upload",
        files={"file": ("broken.pdf", b"%PDF-1.7\ngarbage", "application/pdf")},
    )
    assert corrupt_resp.status_code == 422

    if test_settings.upload_dir.exists():
        assert [p for p in test_settings.upload_dir.rglob("*") if p.is_file()] == []


def test_ownership_and_unauthorized_access_enforced(
    supabase_auth_client: tuple[TestClient, str, str, Path],
) -> None:
    client, secret, supabase_url, upload_dir = supabase_auth_client
    token_a = _make_hs256_token("user-a", secret, supabase_url)
    token_b = _make_hs256_token("user-b", secret, supabase_url)

    # Unauthenticated access is rejected with 401
    assert client.get("/api/profile").status_code == 401
    assert client.put("/api/profile", json={"full_name": "Anon"}).status_code == 401
    assert client.get("/api/resumes/1").status_code == 401

    pdf_bytes = _build_pdf_bytes(["Alice Smith", "alice@example.com", "Skills: Python, SQL"])
    upload_a = client.post(
        "/api/resumes/upload",
        headers={"Authorization": f"Bearer {token_a}"},
        files={"file": ("alice.pdf", pdf_bytes, "application/pdf")},
    )
    assert upload_a.status_code == 201
    resume_a_id = upload_a.json()["resume"]["id"]

    # User B cannot view User A's profile, resume metadata, resume file, or link User A's resume
    headers_b = {"Authorization": f"Bearer {token_b}"}
    assert client.get("/api/profile", headers=headers_b).status_code == 404
    assert client.get(f"/api/resumes/{resume_a_id}", headers=headers_b).status_code == 404
    assert client.get(f"/api/resumes/{resume_a_id}/file", headers=headers_b).status_code == 404
    link_attempt = client.put(
        "/api/profile",
        headers=headers_b,
        json={"full_name": "Bob", "active_resume_id": resume_a_id},
    )
    assert link_attempt.status_code == 404

    # User B uploading identical bytes gets their own isolated ResumeDocument & Profile
    upload_b = client.post(
        "/api/resumes/upload",
        headers=headers_b,
        files={"file": ("bob_copy.pdf", pdf_bytes, "application/pdf")},
    )
    assert upload_b.status_code == 201
    assert upload_b.json()["is_duplicate"] is False
    assert upload_b.json()["resume"]["id"] != resume_a_id

    stored_files = [p for p in upload_dir.rglob("*") if p.is_file()]
    assert len(stored_files) == 2


def test_storage_failure_rolls_back_db_and_db_failure_cleans_up_storage(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db_path = tmp_path / "failure_cleanup.db"
    upload_dir = tmp_path / "uploads"
    settings = Settings(
        app_env="development",
        database_url=f"sqlite:///{db_path.as_posix()}",
        upload_dir=upload_dir,
        auth_mode="local_dev",
        storage_backend="local",
    )
    engine = create_engine_from_url(settings.database_url)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    class FailingStorage(LocalStorageBackend):
        def save(self, key: str, content: bytes, content_type: str) -> None:
            raise StorageError("simulated remote storage outage")

    def override_get_db() -> Generator[Session]:
        db = session_local()
        try:
            yield db
        finally:
            db.close()

    from app.api.routes.candidate import get_storage

    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_storage] = lambda: FailingStorage(upload_dir)

    pdf_bytes = _build_pdf_bytes(["Sam Lee", "sam@example.com", "Skills: Python, FastAPI"])

    try:
        with TestClient(app) as client:
            resp = client.post(
                "/api/resumes/upload",
                files={"file": ("sam.pdf", pdf_bytes, "application/pdf")},
            )
            assert resp.status_code == 502
            assert "storage" in resp.json()["detail"].lower()

        with session_local() as db:
            assert db.query(ResumeDocument).count() == 0
            assert db.query(CandidateProfile).count() == 0

        # Now test DB commit failure after storage.save() succeeds -> file must be deleted
        app.dependency_overrides[get_storage] = lambda: LocalStorageBackend(upload_dir)

        class BrokenCommitSession(Session):
            def commit(self) -> None:
                raise RuntimeError("simulated db commit failure")

        broken_session_local = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=engine,
            class_=BrokenCommitSession,
        )

        def override_broken_db() -> Generator[Session]:
            db = broken_session_local()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_broken_db

        with TestClient(app, raise_server_exceptions=False) as client:
            resp = client.post(
                "/api/resumes/upload",
                files={"file": ("sam.pdf", pdf_bytes, "application/pdf")},
            )
            assert resp.status_code == 500

        # Stored file must have been cleaned up, leaving zero orphaned files
        assert [p for p in upload_dir.rglob("*") if p.is_file()] == []
        with session_local() as db:
            assert db.query(ResumeDocument).count() == 0
            assert db.query(CandidateProfile).count() == 0
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_cross_user_active_resume_metadata_never_leaks_on_profile_read(
    tmp_path: Path,
) -> None:
    secret = "cross-user-test-jwt-secret-32-bytes!"
    supabase_url = "https://demo.supabase.co"
    db_path = tmp_path / "cross_user_resume.db"
    upload_dir = tmp_path / "uploads"
    settings = Settings(
        app_env="development",
        database_url=f"sqlite:///{db_path.as_posix()}",
        upload_dir=upload_dir,
        auth_mode="supabase",
        supabase_url=supabase_url,
        supabase_jwt_secret=secret,
        storage_backend="local",
        ai_provider="mock",
    )
    engine = create_engine_from_url(settings.database_url)
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db() -> Generator[Session]:
        db = session_local()
        try:
            yield db
        finally:
            db.close()

    app = create_app()
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_db] = override_get_db

    headers_a = {"Authorization": f"Bearer {_make_hs256_token('user-a', secret, supabase_url)}"}
    headers_b = {"Authorization": f"Bearer {_make_hs256_token('user-b', secret, supabase_url)}"}

    try:
        with TestClient(app) as client:
            pdf_a = _build_pdf_bytes(["Alice Secret", "alice@example.com", "Skills: Python"])
            upload_a = client.post(
                "/api/resumes/upload",
                headers=headers_a,
                files={"file": ("alice_secret.pdf", pdf_a, "application/pdf")},
            )
            assert upload_a.status_code == 201
            resume_a_id = upload_a.json()["resume"]["id"]
            resume_a_sha = upload_a.json()["resume"]["sha256_hash"]

            create_b = client.put(
                "/api/profile",
                headers=headers_b,
                json={"full_name": "Bob User", "active_resume_id": None},
            )
            assert create_b.status_code == 200

            # Direct cross-user link attempt via API is rejected with 404.
            bad_put = client.put(
                "/api/profile",
                headers=headers_b,
                json={"full_name": "Bob User", "active_resume_id": resume_a_id},
            )
            assert bad_put.status_code == 404

            # Simulate an unexpected cross-user active_resume_id already in DB.
            with session_local() as db:
                profile_b = (
                    db.query(CandidateProfile).filter(CandidateProfile.owner_id == "user-b").one()
                )
                profile_b.active_resume_id = resume_a_id
                db.commit()

            # Service-level check strips foreign active_resume without dirtying the session.
            from app.services.candidate_service import get_profile_for_owner

            with session_local() as db:
                loaded_b = get_profile_for_owner(db, "user-b")
                assert loaded_b is not None
                assert loaded_b.active_resume is None
                assert loaded_b.active_resume_id is None
                assert not db.dirty

            # API reads must never expose User A's resume metadata.
            profile_resp_b = client.get("/api/profile", headers=headers_b)
            assert profile_resp_b.status_code == 200
            body_b = profile_resp_b.json()
            assert body_b["active_resume"] is None
            assert body_b["active_resume_id"] is None
            assert "alice_secret.pdf" not in profile_resp_b.text
            assert resume_a_sha not in profile_resp_b.text

            pdf_b = _build_pdf_bytes(["Bob Resume", "bob@example.com", "Skills: FastAPI"])
            upload_b = client.post(
                "/api/resumes/upload",
                headers=headers_b,
                files={"file": ("bob.pdf", pdf_b, "application/pdf")},
            )
            assert upload_b.status_code == 201
            assert upload_b.json()["saved_profile"]["active_resume"] is None
            assert "alice_secret.pdf" not in upload_b.text

            # Owner A's own active_resume continues to load normally.
            profile_resp_a = client.get("/api/profile", headers=headers_a)
            assert profile_resp_a.status_code == 200
            assert profile_resp_a.json()["active_resume"]["id"] == resume_a_id
            assert (
                profile_resp_a.json()["active_resume"]["original_filename"] == "alice_secret.pdf"
            )
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
