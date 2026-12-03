import io
import re
import zipfile
from dataclasses import dataclass

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.oxml.table import CT_Tc
from docx.table import Table
from docx.text.paragraph import Paragraph
from lxml.etree import XMLSyntaxError
from pypdf import PdfReader
from pypdf.errors import FileNotDecryptedError, PdfReadError

from app.services.parsers.exceptions import (
    CorruptedResumeError,
    EmptyOrScannedResumeError,
    EncryptedResumeError,
)
from app.services.parsers.file_validator import ResumeExtension

MIN_EXTRACTED_NON_WHITESPACE_CHARS = 20


@dataclass(frozen=True)
class ExtractedResumeText:
    """Normalized plain text extracted from a PDF or DOCX resume."""

    text: str
    page_count: int
    warnings: list[str]


def _normalize_text(raw_text: str) -> str:
    """Collapse excessive spaces/blank lines while preserving line structure."""
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw_text.splitlines()]
    collapsed: list[str] = []
    previous_blank = True
    for line in lines:
        if not line:
            if not previous_blank:
                collapsed.append("")
            previous_blank = True
        else:
            collapsed.append(line)
            previous_blank = False
    return "\n".join(collapsed).strip()


def _non_whitespace_length(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def _extract_pdf_text(content: bytes) -> ExtractedResumeText:
    try:
        reader = PdfReader(io.BytesIO(content))
        if reader.is_encrypted:
            raise EncryptedResumeError(
                "Password-protected or encrypted PDFs are not supported."
            )

        page_texts: list[str] = []
        pages_with_images = 0
        empty_pages = 0

        for page in reader.pages:
            text = _normalize_text(page.extract_text() or "")
            if _non_whitespace_length(text) == 0:
                empty_pages += 1
            if len(page.images) > 0:
                pages_with_images += 1
            if text:
                page_texts.append(text)
    except EncryptedResumeError:
        raise
    except FileNotDecryptedError as exc:
        raise EncryptedResumeError(
            "Password-protected or encrypted PDFs are not supported."
        ) from exc
    except (PdfReadError, ValueError, KeyError, EOFError, IndexError) as exc:
        raise CorruptedResumeError(
            "Unable to extract text from PDF; the file appears corrupted."
        ) from exc

    combined_text = _normalize_text("\n\n".join(page_texts))
    if _non_whitespace_length(combined_text) < MIN_EXTRACTED_NON_WHITESPACE_CHARS:
        if pages_with_images > 0:
            raise EmptyOrScannedResumeError(
                "This PDF appears to be an image-only (scanned) document with no "
                "selectable text. Please upload a text-based PDF or DOCX."
            )
        raise EmptyOrScannedResumeError("No readable text could be extracted from this PDF.")

    warnings: list[str] = []
    if empty_pages > 0:
        warnings.append(
            f"{empty_pages} page(s) in the PDF contained no extractable text "
            "(they may be images or blank pages)."
        )

    return ExtractedResumeText(
        text=combined_text,
        page_count=len(reader.pages),
        warnings=warnings,
    )


def _extract_table_lines(table: Table) -> list[str]:
    lines: list[str] = []
    seen_tcs: set[CT_Tc] = set()
    for row in table.rows:
        cell_values: list[str] = []
        for cell in row.cells:
            if cell._tc in seen_tcs:
                continue
            seen_tcs.add(cell._tc)
            cell_text = _normalize_text(cell.text)
            if cell_text:
                cell_values.append(cell_text.replace("\n", " / "))
        if cell_values:
            lines.append(" | ".join(cell_values))
    return lines


def _extract_docx_text(content: bytes) -> ExtractedResumeText:
    try:
        document = Document(io.BytesIO(content))
        blocks: list[str] = []

        for item in document.iter_inner_content():
            if isinstance(item, Paragraph):
                cleaned = _normalize_text(item.text)
                if cleaned:
                    blocks.append(cleaned)
            elif isinstance(item, Table):
                blocks.extend(_extract_table_lines(item))
    except (PackageNotFoundError, zipfile.BadZipFile, XMLSyntaxError, KeyError, ValueError) as exc:
        raise CorruptedResumeError(
            "Unable to extract text from DOCX; the file appears corrupted."
        ) from exc

    combined_text = _normalize_text("\n".join(blocks))
    if _non_whitespace_length(combined_text) < MIN_EXTRACTED_NON_WHITESPACE_CHARS:
        raise EmptyOrScannedResumeError("No readable text could be extracted from this DOCX.")

    return ExtractedResumeText(
        text=combined_text,
        page_count=1,
        warnings=[],
    )


def extract_resume_text(content: bytes, extension: ResumeExtension) -> ExtractedResumeText:
    """Extract normalized plain text from a validated PDF or DOCX payload."""
    if extension == "pdf":
        return _extract_pdf_text(content)
    return _extract_docx_text(content)
