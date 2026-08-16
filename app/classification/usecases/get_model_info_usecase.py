from __future__ import annotations

from app.classification.dto import ModelInfoDTO
from app.classification.ports import Classifier


class GetModelInfoUseCase:
    def __init__(self, classifier: Classifier) -> None:
        self._classifier = classifier

    def execute(self) -> ModelInfoDTO:
        return ModelInfoDTO(
            version=self._classifier.version,
            categories=list(self._classifier.categories),
            confidence_threshold=self._classifier.confidence_threshold,
        )
