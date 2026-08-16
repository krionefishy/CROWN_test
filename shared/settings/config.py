from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Settings:
    model_path: Path
    confidence_threshold: float
    max_file_size_bytes: int

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            model_path=Path(os.getenv("MODEL_PATH", "models/classifier.joblib")),
            confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.55")),
            max_file_size_bytes=int(os.getenv("MAX_FILE_SIZE_BYTES", str(10 * 1024 * 1024))),
        )
