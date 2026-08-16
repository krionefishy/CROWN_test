from __future__ import annotations

import argparse
import csv
import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from app.classification.services.ml_pipeline import build_pipeline

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_dataset(path: Path) -> tuple[list[str], list[str]]:
    with path.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    texts = [row["text"].strip() for row in rows]
    labels = [row["label"].strip() for row in rows]
    if not rows or any(not text or not label for text, label in zip(texts, labels, strict=True)):
        raise ValueError("Dataset is empty or contains blank values")
    if len(set(labels)) < 2:
        raise ValueError("Dataset must contain at least two categories")
    return texts, labels


def train(dataset_path: Path, model_path: Path, report_path: Path) -> dict[str, object]:
    texts, labels = load_dataset(dataset_path)
    min_class_size = min(labels.count(label) for label in set(labels))
    folds = min(5, min_class_size)
    if folds < 2:
        raise ValueError("Every category must contain at least two examples")

    cross_validation = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    evaluation_pipeline = build_pipeline()
    predicted = cross_val_predict(evaluation_pipeline, texts, labels, cv=cross_validation)
    categories = sorted(set(labels))
    report: dict[str, object] = {
        "dataset_size": len(texts),
        "categories": categories,
        "folds": folds,
        "accuracy": accuracy_score(labels, predicted),
        "macro_f1": f1_score(labels, predicted, average="macro"),
        "classification_report": classification_report(
            labels, predicted, labels=categories, output_dict=True, zero_division=0
        ),
        "confusion_matrix": confusion_matrix(labels, predicted, labels=categories).tolist(),
    }

    final_pipeline = build_pipeline()
    final_pipeline.fit(texts, labels)
    artifact = {
        "version": datetime.now(UTC).strftime("%Y%m%d.%H%M%S"),
        "trained_at": datetime.now(UTC).isoformat(),
        "pipeline": final_pipeline,
        "metrics": report,
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, model_path)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train the Crown TZ classifier")
    parser.add_argument("--dataset", type=Path, default=PROJECT_ROOT / "data/raw/requirements.csv")
    parser.add_argument("--model", type=Path, default=PROJECT_ROOT / "models/classifier.joblib")
    parser.add_argument("--report", type=Path, default=PROJECT_ROOT / "reports/metrics.json")
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    metrics = train(arguments.dataset, arguments.model, arguments.report)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
