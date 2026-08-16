from dishka import Provider, Scope, provide

from app.classification.ports import Classifier, DocumentTextExtractor
from app.classification.services import DocumentExtractor, SklearnClassifier
from app.classification.usecases import (
    ClassifyBatchUseCase,
    ClassifyDocumentUseCase,
    ClassifyTextUseCase,
    GetModelInfoUseCase,
)
from shared.settings import Settings


class ClassificationAdapterProvider(Provider):
    scope = Scope.APP

    @provide
    def classifier(self, settings: Settings) -> Classifier:
        return SklearnClassifier(
            model_path=settings.model_path,
            confidence_threshold=settings.confidence_threshold,
        )

    @provide
    def extractor(self) -> DocumentTextExtractor:
        return DocumentExtractor()


class ClassificationUsecaseProvider(Provider):
    scope = Scope.REQUEST

    classify_text = provide(ClassifyTextUseCase)
    get_model_info = provide(GetModelInfoUseCase)

    @provide
    def classify_batch(self, classify_text: ClassifyTextUseCase) -> ClassifyBatchUseCase:
        return ClassifyBatchUseCase(classify_text)

    @provide
    def classify_document(
        self,
        extractor: DocumentTextExtractor,
        classify_text: ClassifyTextUseCase,
        settings: Settings,
    ) -> ClassifyDocumentUseCase:
        return ClassifyDocumentUseCase(
            extractor=extractor,
            classify_text=classify_text,
            max_file_size_bytes=settings.max_file_size_bytes,
        )
