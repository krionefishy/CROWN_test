from __future__ import annotations

from dataclasses import dataclass

import pytest

from app.classification.exceptions import DocumentTooLargeError, InvalidTextError
from app.classification.models import Classification
from app.classification.usecases import (
    ClassifyBatchUseCase,
    ClassifyDocumentUseCase,
    ClassifyTextUseCase,
)


@dataclass
class FakeClassifier:
    ready: bool = True
    version: str = "test"
    categories: tuple[str, ...] = ("Веб-разработка",)
    confidence_threshold: float = 0.5

    def predict(self, text: str) -> Classification:
        return Classification(
            category="Веб-разработка",
            confidence=0.9,
            requires_review=False,
            alternatives=(),
            model_version=self.version,
        )


@dataclass
class FakeExtractor:
    supported_extensions: tuple[str, ...] = (".txt",)

    def extract(self, filename: str, data: bytes) -> str:
        return data.decode()


def test_classify_text_normalizes_whitespace() -> None:
    classifier = FakeClassifier()
    use_case = ClassifyTextUseCase(classifier)

    result = use_case.execute("  Создать   веб-сервис  ")

    assert result.category == "Веб-разработка"


def test_classify_text_rejects_empty_input() -> None:
    with pytest.raises(InvalidTextError):
        ClassifyTextUseCase(FakeClassifier()).execute("  ")


def test_batch_enforces_its_limit() -> None:
    use_case = ClassifyBatchUseCase(ClassifyTextUseCase(FakeClassifier()), max_batch_size=2)

    with pytest.raises(InvalidTextError, match="at most 2"):
        use_case.execute(["one", "two", "three"])


def test_document_use_case_sanitizes_filename() -> None:
    use_case = ClassifyDocumentUseCase(
        FakeExtractor(),
        ClassifyTextUseCase(FakeClassifier()),
        max_file_size_bytes=100,
    )

    result = use_case.execute("../../brief.txt", b"Create web service")

    assert result.filename == "brief.txt"
    assert result.extracted_characters == len("Create web service")


def test_document_use_case_enforces_size_limit() -> None:
    use_case = ClassifyDocumentUseCase(
        FakeExtractor(),
        ClassifyTextUseCase(FakeClassifier()),
        max_file_size_bytes=3,
    )

    with pytest.raises(DocumentTooLargeError):
        use_case.execute("brief.txt", b"four")
