from __future__ import annotations

from pydantic import BaseModel, Field

from app.classification.models import Classification


class CategoryScoreDTO(BaseModel):
    category: str
    confidence: float = Field(ge=0, le=1)


class ClassificationDTO(BaseModel):
    category: str
    confidence: float = Field(ge=0, le=1)
    requires_review: bool
    alternatives: list[CategoryScoreDTO]
    model_version: str

    @classmethod
    def from_model(cls, result: Classification) -> ClassificationDTO:
        return cls(
            category=result.category,
            confidence=result.confidence,
            requires_review=result.requires_review,
            alternatives=[
                CategoryScoreDTO(category=item.category, confidence=item.confidence)
                for item in result.alternatives
            ],
            model_version=result.model_version,
        )


class FileClassificationDTO(ClassificationDTO):
    filename: str
    extracted_characters: int


class BatchClassificationDTO(BaseModel):
    results: list[ClassificationDTO]


class ModelInfoDTO(BaseModel):
    version: str
    categories: list[str]
    confidence_threshold: float
