from __future__ import annotations

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter

from app.classification.api import router as classification_router
from app.classification.ports import Classifier

api_router = APIRouter(route_class=DishkaRoute)


@api_router.get("/health", tags=["system"], summary="Проверить готовность сервиса")
async def health(classifier: FromDishka[Classifier]) -> dict[str, str | bool]:
    ready = classifier.ready
    return {"status": "ok" if ready else "degraded", "modelReady": ready}


api_router.include_router(
    classification_router,
    prefix="/classification",
    tags=["classification"],
)
