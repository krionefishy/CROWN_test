from dishka import Provider

from shared.di.providers.app import AppProvider
from shared.di.providers.classification import (
    ClassificationAdapterProvider,
    ClassificationUsecaseProvider,
)

ALL_PROVIDERS: tuple[Provider, ...] = (
    AppProvider(),
    ClassificationAdapterProvider(),
    ClassificationUsecaseProvider(),
)
