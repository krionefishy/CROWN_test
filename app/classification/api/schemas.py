from __future__ import annotations

from pydantic import BaseModel, Field


class ClassificationRequest(BaseModel):
    text: str = Field(min_length=3, max_length=100_000)


class BatchClassificationRequest(BaseModel):
    items: list[ClassificationRequest] = Field(min_length=1, max_length=100)
