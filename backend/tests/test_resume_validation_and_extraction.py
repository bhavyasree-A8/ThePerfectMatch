import asyncio
import hashlib
import io
import zipfile

import pytest
from docx import Document
from fastapi import UploadFile
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.services.parsers import (
    CorruptedResumeError,
    EmptyFileError,
    EmptyOrScannedResumeError,
    EncryptedResumeError,
    FileTooLargeError,
    InvalidFilenameError,
    UnsupportedFileTypeError,
    ZipBombError,
    extract_resume_text,
    sanitize_filename,
    validate_resume_bytes,
    validate_upload_file,
)
from app.services.parsers.file_validator import MAX_DOCX_ENTRIES


def _escape_pdf_string(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_text_pdf_bytes(pages_lines: list[list[str]], *, encrypted: bool = False) -> bytes:
    writer = PdfWriter()
    for lines in pages_lines:
        page = writer.add_blank_page(width=612, height=792)
        if lines:
            font_dict = DictionaryObject(
                {
                    NameObject("/Type"): NameObject("/Font"),
                    NameObject("/Subtype"): NameObject("/Type1"),
                    NameObject("/BaseFont"): NameObject("/Helvetica"),
                }
            )
            resources = DictionaryObject(
                {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_dict})}
            )
            page[NameObject("/Resources")] = resources

            commands = ["BT", "/F1 12 Tf", "72 720 Td"]
            for idx, line in enumerate(lines):
                if idx > 0:
                    commands.append("0 -18 Td")
                commands.append(f"({_escape_pdf_string(line)}) Tj")
            commands.append("ET")

            stream = DecodedStreamObject()
            stream.set_data("\n".join(commands).encode("latin-1"))
            stream_ref = writer._add_object(stream)
            page[NameObject("/Contents")] = stream_ref

    if encrypted:
        writer.encrypt("test-password")

    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def _build_image_only_pdf_bytes() -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)

    image_stream = DecodedStreamObject()
    image_stream[NameObject("/Type")] = NameObject("/XObject")
    image_stream[NameObject("/Subtype")] = NameObject("/Image")
    image_stream[NameObject("/Width")] = NameObject("1")  # overridden cleanly below
    image_stream.update(
        {
            NameObject("/Width"): pypdf_number(1),
            NameObject("/Height"): pypdf_number(1),
            NameObject("/ColorSpace"): NameObject("/DeviceGray"),
            NameObject("/BitsPerComponent"): pypdf_number(8),
        }
    )
    image_stream.set_data(b"\x80")
    image_ref = writer._add_object(image_stream)

    resources = DictionaryObject(
        {NameObject("/XObject"): DictionaryObject({NameObject("/Im1"): image_ref})}
    )
    page[NameObject("/Resources")] = resources

    content = DecodedStreamObject()
    content.set_data(b"q 100 0 0 100 72 600 cm /Im1 Do Q")
    page[NameObject("/Contents")] = writer._add_object(content)

    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def pypdf_number(value: int):
    from pypdf.generic import NumberObject

    return NumberObject(value)


def _build_docx_bytes(
    paragraphs: list[str],
    table_rows: list[list[str]] | None = None,
    *,
    merge_first_row: bool = False,
    vertical_merge_col0_rows: tuple[int, int] | None = None,
) -> bytes:
    doc = Document()
    for para in paragraphs:
        doc.add_paragraph(para)
    if table_rows:
        table = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        if merge_first_row and len(table_rows[0]) > 1:
            table.cell(0, 0).merge(table.cell(0, 1))
        if vertical_merge_col0_rows is not None:
            start_row, end_row = vertical_merge_col0_rows
            table.cell(start_row, 0).merge(table.cell(end_row, 0))
        for r_idx, row_values in enumerate(table_rows):
            for c_idx, val in enumerate(row_values):
                if val:
                    table.cell(r_idx, c_idx).text = val
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_sanitize_filename_strips_paths_and_rejects_invalid() -> None:
    assert sanitize_filename("../../secret/My Resume.pdf") == "My Resume.pdf"
    assert sanitize_filename(r"C:\Users\Alice\cv.docx") == "cv.docx"

    with pytest.raises(InvalidFilenameError):
        sanitize_filename(None)
    with pytest.raises(InvalidFilenameError):
        sanitize_filename("   ")
    with pytest.raises(InvalidFilenameError):
        sanitize_filename("..")


def test_valid_pdf_validation_and_text_extraction() -> None:
    pdf_bytes = _build_text_pdf_bytes(
        [["Jane Doe", "Senior Backend Engineer", "Skills: Python, FastAPI, SQLAlchemy"]]
    )
    validated = validate_resume_bytes("jane_resume.PDF", pdf_bytes, max_size_bytes=5_000_000)

    assert validated.extension == "pdf"
    assert validated.mime_type == "application/pdf"
    assert validated.file_size_bytes == len(pdf_bytes)
    assert validated.sha256_hash == hashlib.sha256(pdf_bytes).hexdigest()

    extracted = extract_resume_text(validated.content, validated.extension)
    assert "Jane Doe" in extracted.text
    assert "Python, FastAPI, SQLAlchemy" in extracted.text
    assert extracted.page_count == 1
    assert extracted.warnings == []


def test_valid_docx_extracts_paragraphs_and_tables_without_merged_duplicates() -> None:
    docx_bytes = _build_docx_bytes(
        paragraphs=["Alex Rivera", "Backend Developer"],
        table_rows=[
            ["Technical Skills", "", "Level"],
            ["Backend", "Python", "Python"],
            ["", "FastAPI", "PostgreSQL, Docker"],
        ],
        merge_first_row=True,
        vertical_merge_col0_rows=(1, 2),
    )
    validated = validate_resume_bytes("alex.docx", docx_bytes, max_size_bytes=5_000_000)

    assert validated.extension == "docx"
    extracted = extract_resume_text(validated.content, validated.extension)
    lines = extracted.text.splitlines()
    assert lines == [
        "Alex Rivera",
        "Backend Developer",
        "Technical Skills | Level",
        "Backend | Python | Python",
        "FastAPI | PostgreSQL, Docker",
    ]
    assert extracted.text.count("Technical Skills") == 1
    assert extracted.text.count("Backend") == 2  # Once in "Backend Developer", once in table
    assert lines[3].count("Python") == 2  # Distinct separate cells preserve identical text


def test_bounded_upload_reading_rejects_oversized_and_empty_files() -> None:
    oversized = UploadFile(file=io.BytesIO(b"%PDF-" + b"A" * 2048), filename="big.pdf")
    with pytest.raises(FileTooLargeError):
        asyncio.run(validate_upload_file(oversized, max_size_bytes=1024))

    empty = UploadFile(file=io.BytesIO(b""), filename="empty.pdf")
    with pytest.raises(EmptyFileError):
        asyncio.run(validate_upload_file(empty, max_size_bytes=1024))


def test_spoofed_and_unsupported_extensions_are_rejected() -> None:
    with pytest.raises(UnsupportedFileTypeError):
        validate_resume_bytes("notes.txt", b"Plain text resume content", max_size_bytes=10_000)

    with pytest.raises(UnsupportedFileTypeError):
        validate_resume_bytes("fake.pdf", b"Not actually a PDF file", max_size_bytes=10_000)

    pdf_bytes = _build_text_pdf_bytes([["Valid PDF masquerading as docx"]])
    with pytest.raises(UnsupportedFileTypeError):
        validate_resume_bytes("renamed.docx", pdf_bytes, max_size_bytes=100_000)

    # Valid ZIP archive missing word/document.xml should be rejected as non-DOCX
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w") as zf:
        zf.writestr("readme.txt", "hello")
    with pytest.raises(UnsupportedFileTypeError):
        validate_resume_bytes("archive.docx", zip_buf.getvalue(), max_size_bytes=100_000)


def test_docx_zip_bomb_protections() -> None:
    # 1. Excessive uncompressed size (26 MB of zeros compresses to ~26 KB)
    bomb_buf = io.BytesIO()
    with zipfile.ZipFile(bomb_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("word/document.xml", "<w:document/>")
        zf.writestr("word/media/bomb.bin", b"0" * (26 * 1024 * 1024))

    bomb_bytes = bomb_buf.getvalue()
    assert len(bomb_bytes) < 5 * 1024 * 1024
    with pytest.raises(ZipBombError):
        validate_resume_bytes("bomb.docx", bomb_bytes, max_size_bytes=5 * 1024 * 1024)

    # 2. Excessive archive entry count
    many_entries_buf = io.BytesIO()
    with zipfile.ZipFile(many_entries_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("word/document.xml", "<w:document/>")
        for idx in range(MAX_DOCX_ENTRIES + 5):
            zf.writestr(f"word/extra_{idx}.txt", "x")
    with pytest.raises(ZipBombError):
        validate_resume_bytes("many.docx", many_entries_buf.getvalue(), max_size_bytes=5_000_000)


def test_encrypted_pdf_raises_clear_error() -> None:
    encrypted_pdf = _build_text_pdf_bytes([["Secret Resume Content"]], encrypted=True)
    validated = validate_resume_bytes("locked.pdf", encrypted_pdf, max_size_bytes=5_000_000)

    with pytest.raises(EncryptedResumeError):
        extract_resume_text(validated.content, validated.extension)


def test_corrupted_pdf_and_docx_raise_clear_errors() -> None:
    corrupted_pdf = b"%PDF-1.7\n%%corrupted-binary-data"
    validated_pdf = validate_resume_bytes("broken.pdf", corrupted_pdf, max_size_bytes=5_000_000)
    with pytest.raises(CorruptedResumeError):
        extract_resume_text(validated_pdf.content, validated_pdf.extension)

    corrupted_docx = b"PK\x03\x04not-a-valid-zip-central-directory"
    with pytest.raises(CorruptedResumeError):
        validate_resume_bytes("broken.docx", corrupted_docx, max_size_bytes=5_000_000)


def test_empty_and_image_only_scanned_pdfs_are_rejected_gracefully() -> None:
    blank_pdf = _build_text_pdf_bytes([[]])
    validated_blank = validate_resume_bytes("blank.pdf", blank_pdf, max_size_bytes=5_000_000)
    with pytest.raises(EmptyOrScannedResumeError, match="No readable text"):
        extract_resume_text(validated_blank.content, validated_blank.extension)

    scanned_pdf = _build_image_only_pdf_bytes()
    validated_scanned = validate_resume_bytes("scan.pdf", scanned_pdf, max_size_bytes=5_000_000)
    with pytest.raises(EmptyOrScannedResumeError, match="image-only"):
        extract_resume_text(validated_scanned.content, validated_scanned.extension)


def test_partial_blank_page_pdf_succeeds_with_warning() -> None:
    mixed_pdf = _build_text_pdf_bytes(
        [["Sam Taylor", "Experience: 4 years building Python APIs"], []]
    )
    extracted = extract_resume_text(mixed_pdf, "pdf")
    assert "Sam Taylor" in extracted.text
    assert extracted.page_count == 2
    assert len(extracted.warnings) == 1


def test_empty_docx_raises_empty_error() -> None:
    empty_docx = _build_docx_bytes(paragraphs=["   ", ""])
    with pytest.raises(EmptyOrScannedResumeError):
        extract_resume_text(empty_docx, "docx")
