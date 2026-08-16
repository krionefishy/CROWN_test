from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib

from app.classification.exceptions import ModelNotReadyError
from app.classification.models import CategoryScore, Classification


class SklearnClassifier:
    def __init__(self, model_path: Path, confidence_threshold: float = 0.55) -> None:
        self._model_path = model_path
        self._confidence_threshold = confidence_threshold
        self._artifact: dict[str, Any] | None = None
        if model_path.exists():
            self.reload()

    @property
    def ready(self) -> bool:
        return self._artifact is not None

    @property
    def version(self) -> str:
        return str(self._require_artifact()["version"])

    @property
    def categories(self) -> tuple[str, ...]:
        pipeline = self._require_artifact()["pipeline"]
        return tuple(str(label) for label in pipeline.classes_)

    @property
    def confidence_threshold(self) -> float:
        return self._confidence_threshold

    def reload(self) -> None:
        artifact = joblib.load(self._model_path)
        if not isinstance(artifact, dict) or "pipeline" not in artifact:
            raise ValueError("Unsupported model artifact")
        self._artifact = artifact

    def predict(self, text: str) -> Classification:
        artifact = self._require_artifact()
        pipeline = artifact["pipeline"]
        probabilities = pipeline.predict_proba([text])[0]
        ranked = sorted(
            zip(pipeline.classes_, probabilities, strict=True),
            key=lambda item: float(item[1]),
            reverse=True,
        )
        best_label, best_probability = ranked[0]
        confidence = float(best_probability)
        requires_review = confidence < self._confidence_threshold
        return Classification(
            category="Не определено" if requires_review else str(best_label),
            confidence=confidence,
            requires_review=requires_review,
            alternatives=tuple(
                CategoryScore(category=str(label), confidence=float(score))
                for label, score in ranked[1:3]
            ),
            model_version=str(artifact["version"]),
        )

    def _require_artifact(self) -> dict[str, Any]:
        if self._artifact is None:
            raise ModelNotReadyError(
                f"Model is not available at {self._model_path}. Run training/train.py first."
            )
        return self._artifact
