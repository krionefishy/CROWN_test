from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, cast

from fastapi import FastAPI, File, HTTPException, Request, UploadFile, status

from app.config import Settings
from app.extraction import DocumentExtractionError, extract_text, supported_extensions
from app.ml.service import ClassifierService, ModelNotReadyError
from app.schemas import (
    BatchClassificationRequest,
    BatchClassificationResponse,
    ClassificationRequest,
    ClassificationResponse,
    FileClassificationResponse,
    HealthResponse,
    ModelInfoResponse,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.classifier = ClassifierService(
            model_path=app_settings.model_path,
            confidence_threshold=app_settings.confidence_threshold,
        )
        yield

    app = FastAPI(
        title="Crown TZ Classifier",
        version="0.1.0",
        description="Classification of technical specifications from text and documents.",
        lifespan=lifespan,
    )

    def classifier(request: Request) -> ClassifierService:
        return cast(ClassifierService, request.app.state.classifier)

    def predict_or_503(service: ClassifierService, text: str) -> ClassificationResponse:
        try:
            return service.predict(text)
        except ModelNotReadyError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
            ) from exc

    @app.get("/health", response_model=HealthResponse, tags=["system"])
    async def health(request: Request) -> HealthResponse:
        ready = classifier(request).ready
        return HealthResponse(status="ok" if ready else "degraded", model_ready=ready)

    @app.get("/api/v1/model/info", response_model=ModelInfoResponse, tags=["system"])
    async def model_info(request: Request) -> ModelInfoResponse:
        service = classifier(request)
        try:
            return ModelInfoResponse(
                version=service.version,
                categories=service.categories,
                confidence_threshold=service.confidence_threshold,
            )
        except ModelNotReadyError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
            ) from exc

    @app.post("/api/v1/classify", response_model=ClassificationResponse, tags=["classification"])
    async def classify_text(
        payload: ClassificationRequest, request: Request
    ) -> ClassificationResponse:
        return predict_or_503(classifier(request), payload.text)

    @app.post(
        "/api/v1/classify/batch",
        response_model=BatchClassificationResponse,
        tags=["classification"],
    )
    async def classify_batch(
        payload: BatchClassificationRequest, request: Request
    ) -> BatchClassificationResponse:
        service = classifier(request)
        return BatchClassificationResponse(
            results=[predict_or_503(service, item.text) for item in payload.items]
        )

    @app.post(
        "/api/v1/classify/file",
        response_model=FileClassificationResponse,
        tags=["classification"],
    )
    async def classify_file(
        request: Request,
        file: Annotated[
            UploadFile,
            File(description=f"Supported: {', '.join(supported_extensions())}"),
        ],
    ) -> FileClassificationResponse:
        filename = Path(file.filename or "upload").name
        data = await file.read(app_settings.max_file_size_bytes + 1)
        if len(data) > app_settings.max_file_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=f"File exceeds {app_settings.max_file_size_bytes} bytes",
            )
        try:
            text = extract_text(filename, data)
        except DocumentExtractionError as exc:
            code = (
                status.HTTP_415_UNSUPPORTED_MEDIA_TYPE
                if "Unsupported file type" in str(exc)
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            )
            raise HTTPException(status_code=code, detail=str(exc)) from exc

        result = predict_or_503(classifier(request), text)
        return FileClassificationResponse(
            **result.model_dump(),
            filename=filename,
            extracted_characters=len(text),
        )

    return app


app = create_app()
