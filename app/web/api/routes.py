from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(include_in_schema=False)

_STATIC_DIRECTORY = Path(__file__).resolve().parents[1] / "static"


@router.get("/", response_class=FileResponse)
async def index() -> FileResponse:
    return FileResponse(_STATIC_DIRECTORY / "index.html")
