from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.classification.exceptions import (
    ClassificationError,
    DocumentExtractionError,
    DocumentTooLargeError,
    InvalidTextError,
    ModelNotReadyError,
    UnsupportedDocumentTypeError,
)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ClassificationError)
    async def classification_error_handler(
        _request: Request, exc: ClassificationError
    ) -> JSONResponse:
        return JSONResponse(status_code=_status_code(exc), content={"detail": str(exc)})


def _status_code(exc: ClassificationError) -> int:
    if isinstance(exc, DocumentTooLargeError):
        return status.HTTP_413_CONTENT_TOO_LARGE
    if isinstance(exc, UnsupportedDocumentTypeError):
        return status.HTTP_415_UNSUPPORTED_MEDIA_TYPE
    if isinstance(exc, (InvalidTextError, DocumentExtractionError)):
        return status.HTTP_422_UNPROCESSABLE_ENTITY
    if isinstance(exc, ModelNotReadyError):
        return status.HTTP_503_SERVICE_UNAVAILABLE
    return status.HTTP_500_INTERNAL_SERVER_ERROR
