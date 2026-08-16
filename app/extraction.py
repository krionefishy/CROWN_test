from __future__ import annotations

from collections.abc import Callable
from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader


class DocumentExtractionError(ValueError):
    pass


def _normalize(text: str) -> str:
    lines = (" ".join(line.split()) for line in text.replace("\x00", "").splitlines())
    return "\n".join(line for line in lines if line).strip()


def _extract_plain(data: bytes) -> str:
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DocumentExtractionError("Text file must use UTF-8 encoding") from exc


def _extract_docx(data: bytes) -> str:
    try:
        document = Document(BytesIO(data))
    except Exception as exc:
        raise DocumentExtractionError("DOCX file is damaged or has an invalid format") from exc

    parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    for table in document.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells if cell.text.strip())
    return "\n".join(parts)


def _extract_pdf(data: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise DocumentExtractionError("Password-protected PDF files are not supported")
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except DocumentExtractionError:
        raise
    except Exception as exc:
        raise DocumentExtractionError("PDF file is damaged or has an invalid format") from exc


EXTRACTORS: dict[str, Callable[[bytes], str]] = {
    ".txt": _extract_plain,
    ".md": _extract_plain,
    ".docx": _extract_docx,
    ".pdf": _extract_pdf,
}


def supported_extensions() -> list[str]:
    return sorted(EXTRACTORS)


def extract_text(filename: str, data: bytes) -> str:
    extension = Path(filename).suffix.lower()
    extractor = EXTRACTORS.get(extension)
    if extractor is None:
        supported = ", ".join(supported_extensions())
        raise DocumentExtractionError(f"Unsupported file type. Supported extensions: {supported}")

    text = _normalize(extractor(data))
    if len(text) < 3:
        if extension == ".pdf":
            raise DocumentExtractionError(
                "No text layer found in PDF. OCR for scanned documents is not enabled yet."
            )
        raise DocumentExtractionError("The document does not contain enough text")
    return text
