from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.application import create_app
from shared.settings import Settings
from training.train import train


@pytest.fixture(scope="session")
def model_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    directory = tmp_path_factory.mktemp("model")
    path = directory / "classifier.joblib"
    train(
        Path("data/raw/requirements.csv"),
        path,
        directory / "metrics.json",
    )
    return path


@pytest.fixture
def client(model_path: Path) -> Iterator[TestClient]:
    settings = Settings(
        model_path=model_path,
        confidence_threshold=0.40,
        max_file_size_bytes=1024 * 1024,
    )
    with TestClient(create_app(settings)) as test_client:
        yield test_client
