from __future__ import annotations

from pathlib import Path

from app.classification.dto import FileClassificationDTO
from app.classification.exceptions import DocumentTooLargeError
from app.classification.ports import DocumentTextExtractor
from app.classification.usecases.classify_text_usecase import ClassifyTextUseCase


class ClassifyDocumentUseCase:
    def __init__(
        self,
        extractor: DocumentTextExtractor,
        classify_text: ClassifyTextUseCase,
        max_file_size_bytes: int,
    ) -> None:
        self._extractor = extractor
        self._classify_text = classify_text
        self._max_file_size_bytes = max_file_size_bytes

    @property
    def max_file_size_bytes(self) -> int:
        return self._max_file_size_bytes

    @property
    def supported_extensions(self) -> tuple[str, ...]:
        return self._extractor.supported_extensions

    def execute(self, filename: str, data: bytes) -> FileClassificationDTO:
        safe_filename = Path(filename).name
        if len(data) > self._max_file_size_bytes:
            raise DocumentTooLargeError(f"File exceeds {self._max_file_size_bytes} bytes")

        text = self._extractor.extract(safe_filename, data)
        classification = self._classify_text.execute(text)
        return FileClassificationDTO(
            **classification.model_dump(),
            filename=safe_filename,
            extracted_characters=len(text),
        )
