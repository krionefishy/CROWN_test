from pathlib import Path

from app.classification.services import SklearnClassifier
from app.classification.usecases import ClassifyTextUseCase


def test_predicts_clear_mobile_example(model_path: Path) -> None:
    use_case = ClassifyTextUseCase(SklearnClassifier(model_path, confidence_threshold=0.0))

    result = use_case.execute("Разработать Android приложение с push уведомлениями")

    assert result.category == "Мобильное приложение"
    assert 0 <= result.confidence <= 1
    assert len(result.alternatives) == 2


def test_applies_review_threshold(model_path: Path) -> None:
    use_case = ClassifyTextUseCase(SklearnClassifier(model_path, confidence_threshold=1.0))

    result = use_case.execute("Необходимо выполнить комплекс работ")

    assert result.category == "Не определено"
    assert result.requires_review is True
