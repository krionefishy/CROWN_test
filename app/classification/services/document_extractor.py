from __future__ import annotations

from collections.abc import Callable
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from docx import Document
from pypdf import PdfReader

from app.classification.exceptions import (
    DocumentExtractionError,
    UnsupportedDocumentTypeError,
)


class DocumentExtractor:
    _MAX_DOCX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
    _MAX_PDF_PAGES = 500

    def __init__(self) -> None:
        self._extractors: dict[str, Callable[[bytes], str]] = {
            ".txt": self._extract_plain,
            ".md": self._extract_plain,
            ".docx": self._extract_docx,
            ".pdf": self._extract_pdf,
        }

    @property
    def supported_extensions(self) -> tuple[str, ...]:
        return tuple(sorted(self._extractors))

    def extract(self, filename: str, data: bytes) -> str:
        extension = Path(filename).suffix.lower()
        extractor = self._extractors.get(extension)
        if extractor is None:
            supported = ", ".join(self.supported_extensions)
            raise UnsupportedDocumentTypeError(
                f"Unsupported file type. Supported extensions: {supported}"
            )
        self._validate_signature(extension, data)
        text = self._normalize(extractor(data))
        if len(text) < 3:
            if extension == ".pdf":
                raise DocumentExtractionError(
                    "No text layer found in PDF. OCR for scanned documents is not enabled yet."
                )
            raise DocumentExtractionError("The document does not contain enough text")
        return text

    @staticmethod
    def _normalize(text: str) -> str:
        lines = (" ".join(line.split()) for line in text.replace("\x00", "").splitlines())
        return "\n".join(line for line in lines if line).strip()

    @staticmethod
    def _extract_plain(data: bytes) -> str:
        try:
            return data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise DocumentExtractionError("Text file must use UTF-8 encoding") from exc

    @classmethod
    def _extract_docx(cls, data: bytes) -> str:
        try:
            with ZipFile(BytesIO(data)) as archive:
                members = archive.infolist()
                if sum(member.file_size for member in members) > cls._MAX_DOCX_UNCOMPRESSED_BYTES:
                    raise DocumentExtractionError("DOCX expanded content is too large")
            document = Document(BytesIO(data))
        except DocumentExtractionError:
            raise
        except BadZipFile as exc:
            raise DocumentExtractionError("DOCX file is damaged or has an invalid format") from exc
        except Exception as exc:
            raise DocumentExtractionError("DOCX file is damaged or has an invalid format") from exc
        parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            for row in table.rows:
                parts.extend(cell.text for cell in row.cells if cell.text.strip())
        return "\n".join(parts)

    @classmethod
    def _extract_pdf(cls, data: bytes) -> str:
        try:
            reader = PdfReader(BytesIO(data))
            if reader.is_encrypted:
                raise DocumentExtractionError("Password-protected PDF files are not supported")
            if len(reader.pages) > cls._MAX_PDF_PAGES:
                raise DocumentExtractionError(f"PDF contains more than {cls._MAX_PDF_PAGES} pages")
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except DocumentExtractionError:
            raise
        except Exception as exc:
            raise DocumentExtractionError("PDF file is damaged or has an invalid format") from exc

    @staticmethod
    def _validate_signature(extension: str, data: bytes) -> None:
        if extension == ".pdf" and b"%PDF-" not in data[:1024]:
            raise DocumentExtractionError("File content does not match the PDF format")
        if extension == ".docx" and not data.startswith(b"PK"):
            raise DocumentExtractionError("File content does not match the DOCX format")
