from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.errors import register_error_handlers
from app.api.router import api_router
from app.web.api import router as web_router
from shared.di.providers import ALL_PROVIDERS
from shared.settings import Settings


class Application:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or Settings.from_env()
        self.container: AsyncContainer = make_async_container(
            *ALL_PROVIDERS,
            context={Settings: self.settings},
        )
        self.app = FastAPI(
            title="SpecScope API",
            version="0.1.0",
            description="Classification of technical specifications from text and documents.",
            lifespan=self.lifespan,
        )
        setup_dishka(self.container, self.app)
        self._setup_routes()
        self._setup_error_handlers()

    def _setup_routes(self) -> None:
        self.app.include_router(api_router, prefix="/api/v1")
        self.app.mount(
            "/static",
            StaticFiles(directory=Path(__file__).resolve().parent / "web" / "static"),
            name="static",
        )
        self.app.include_router(web_router)

    def _setup_error_handlers(self) -> None:
        register_error_handlers(self.app)

    @asynccontextmanager
    async def lifespan(self, _app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            await self.container.close()

    def get_app(self) -> FastAPI:
        return self.app


def create_app(settings: Settings | None = None) -> FastAPI:
    return Application(settings).get_app()
