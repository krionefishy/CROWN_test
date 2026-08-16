from dishka import Provider, Scope, from_context

from shared.settings import Settings


class AppProvider(Provider):
    scope = Scope.APP

    settings = from_context(Settings)
