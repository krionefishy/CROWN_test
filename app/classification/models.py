from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CategoryScore:
    category: str
    confidence: float


@dataclass(frozen=True, slots=True)
class Classification:
    category: str
    confidence: float
    requires_review: bool
    alternatives: tuple[CategoryScore, ...]
    model_version: str
