from __future__ import annotations

from app.classification.dto import ClassificationDTO
from app.classification.exceptions import InvalidTextError
from app.classification.ports import Classifier


class ClassifyTextUseCase:
    def __init__(self, classifier: Classifier) -> None:
        self._classifier = classifier

    def execute(self, text: str) -> ClassificationDTO:
        normalized = " ".join(text.split())
        if len(normalized) < 3:
            raise InvalidTextError("Text is empty or too short for classification")
        return ClassificationDTO.from_model(self._classifier.predict(normalized))
