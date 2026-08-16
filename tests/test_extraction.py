from __future__ import annotations

from io import BytesIO

import pytest
from docx import Document
from pypdf import PdfWriter

from app.classification.exceptions import DocumentExtractionError
from app.classification.services import DocumentExtractor

extractor = DocumentExtractor()


def test_extracts_utf8_text() -> None:
    assert extractor.extract("brief.txt", "Создать мобильное приложение".encode()) == (
        "Создать мобильное приложение"
    )


def test_extracts_docx_paragraphs_and_tables() -> None:
    document = Document()
    document.add_paragraph("Разработать веб-портал")
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "Личный кабинет"
    stream = BytesIO()
    document.save(stream)

    result = extractor.extract("brief.docx", stream.getvalue())

    assert "Разработать веб-портал" in result
    assert "Личный кабинет" in result


def test_reports_scanned_pdf_without_text_layer() -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    stream = BytesIO()
    writer.write(stream)

    with pytest.raises(DocumentExtractionError, match="No text layer"):
        extractor.extract("scan.pdf", stream.getvalue())


@pytest.mark.parametrize(
    ("filename", "data", "expected_message"),
    [
        ("fake.pdf", b"plain text", "does not match the PDF"),
        ("fake.docx", b"plain text", "does not match the DOCX"),
    ],
)
def test_rejects_content_that_does_not_match_extension(
    filename: str, data: bytes, expected_message: str
) -> None:
    with pytest.raises(DocumentExtractionError, match=expected_message):
        extractor.extract(filename, data)


def test_rejects_unsupported_extension() -> None:
    with pytest.raises(DocumentExtractionError, match="Unsupported file type"):
        extractor.extract("brief.rtf", b"sample")
