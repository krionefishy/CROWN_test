from __future__ import annotations

from pydantic import BaseModel, Field


class ClassificationRequest(BaseModel):
    text: str = Field(min_length=3, max_length=100_000)


class BatchClassificationRequest(BaseModel):
    items: list[ClassificationRequest] = Field(min_length=1, max_length=100)


class CategoryScore(BaseModel):
    category: str
    confidence: float = Field(ge=0, le=1)


class ClassificationResponse(BaseModel):
    category: str
    confidence: float = Field(ge=0, le=1)
    requires_review: bool
    alternatives: list[CategoryScore]
    model_version: str


class FileClassificationResponse(ClassificationResponse):
    filename: str
    extracted_characters: int


class BatchClassificationResponse(BaseModel):
    results: list[ClassificationResponse]


class HealthResponse(BaseModel):
    status: str
    model_ready: bool


class ModelInfoResponse(BaseModel):
    version: str
    categories: list[str]
    confidence_threshold: float
