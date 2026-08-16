from __future__ import annotations

from app.classification.dto import BatchClassificationDTO
from app.classification.exceptions import InvalidTextError
from app.classification.usecases.classify_text_usecase import ClassifyTextUseCase


class ClassifyBatchUseCase:
    def __init__(self, classify_text: ClassifyTextUseCase, max_batch_size: int = 100) -> None:
        self._classify_text = classify_text
        self._max_batch_size = max_batch_size

    def execute(self, texts: list[str]) -> BatchClassificationDTO:
        if not texts:
            raise InvalidTextError("Batch must contain at least one text")
        if len(texts) > self._max_batch_size:
            raise InvalidTextError(f"Batch must contain at most {self._max_batch_size} texts")
        return BatchClassificationDTO(results=[self._classify_text.execute(text) for text in texts])
