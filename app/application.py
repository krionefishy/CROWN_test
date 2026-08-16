from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from app.api.errors import register_error_handlers
from app.api.router import api_router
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
