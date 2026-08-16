from __future__ import annotations

from io import BytesIO

import pytest
from docx import Document
from pypdf import PdfWriter

from app.extraction import DocumentExtractionError, extract_text


def test_extracts_utf8_text() -> None:
    assert extract_text("brief.txt", "Создать мобильное приложение".encode()) == (
        "Создать мобильное приложение"
    )


def test_extracts_docx_paragraphs_and_tables() -> None:
    document = Document()
    document.add_paragraph("Разработать веб-портал")
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "Личный кабинет"
    stream = BytesIO()
    document.save(stream)

    result = extract_text("brief.docx", stream.getvalue())

    assert "Разработать веб-портал" in result
    assert "Личный кабинет" in result


def test_reports_scanned_pdf_without_text_layer() -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    stream = BytesIO()
    writer.write(stream)

    with pytest.raises(DocumentExtractionError, match="No text layer"):
        extract_text("scan.pdf", stream.getvalue())


def test_rejects_unsupported_extension() -> None:
    with pytest.raises(DocumentExtractionError, match="Unsupported file type"):
        extract_text("brief.rtf", b"sample")
