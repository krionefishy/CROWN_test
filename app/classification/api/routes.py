from __future__ import annotations

from pathlib import Path
from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, File, UploadFile
from starlette.concurrency import run_in_threadpool

from app.classification.api.schemas import (
    BatchClassificationRequest,
    ClassificationRequest,
)
from app.classification.dto import (
    BatchClassificationDTO,
    ClassificationDTO,
    FileClassificationDTO,
    ModelInfoDTO,
)
from app.classification.usecases import (
    ClassifyBatchUseCase,
    ClassifyDocumentUseCase,
    ClassifyTextUseCase,
    GetModelInfoUseCase,
)

router = APIRouter(route_class=DishkaRoute)


@router.post("/text", response_model=ClassificationDTO, summary="Классифицировать текст")
async def classify_text(
    payload: ClassificationRequest,
    usecase: FromDishka[ClassifyTextUseCase],
) -> ClassificationDTO:
    return await run_in_threadpool(usecase.execute, payload.text)


@router.post("/batch", response_model=BatchClassificationDTO, summary="Пакетная классификация")
async def classify_batch(
    payload: BatchClassificationRequest,
    usecase: FromDishka[ClassifyBatchUseCase],
) -> BatchClassificationDTO:
    return await run_in_threadpool(usecase.execute, [item.text for item in payload.items])


@router.post("/file", response_model=FileClassificationDTO, summary="Классифицировать файл")
async def classify_file(
    usecase: FromDishka[ClassifyDocumentUseCase],
    file: Annotated[UploadFile, File(description="Supported: .docx, .md, .pdf, .txt")],
) -> FileClassificationDTO:
    data = await file.read(usecase.max_file_size_bytes + 1)
    return await run_in_threadpool(
        usecase.execute,
        Path(file.filename or "upload").name,
        data,
    )


@router.get("/model", response_model=ModelInfoDTO, summary="Информация о модели")
async def model_info(usecase: FromDishka[GetModelInfoUseCase]) -> ModelInfoDTO:
    return usecase.execute()
