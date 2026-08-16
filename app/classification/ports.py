from __future__ import annotations

from typing import Protocol

from app.classification.models import Classification


class Classifier(Protocol):
    @property
    def ready(self) -> bool: ...

    @property
    def version(self) -> str: ...

    @property
    def categories(self) -> tuple[str, ...]: ...

    @property
    def confidence_threshold(self) -> float: ...

    def predict(self, text: str) -> Classification: ...


class DocumentTextExtractor(Protocol):
    @property
    def supported_extensions(self) -> tuple[str, ...]: ...

    def extract(self, filename: str, data: bytes) -> str: ...
