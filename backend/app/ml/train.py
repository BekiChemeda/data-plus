"""Baseline text-classification training: TF-IDF + Logistic Regression."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sqlalchemy.orm import Session

from app.config import settings
from app.core.enums import TrainingStatus
from app.ml.evaluate import classification_metrics
from app.ml.preprocessing import load_supervised_pairs
from app.models.dataset import Dataset
from app.models.training_run import TrainingRun
from app.models.user import User


class TrainingError(Exception):
    """Raised when a training run cannot proceed (e.g. insufficient data)."""


def _build_pipeline() -> Pipeline:
    return Pipeline(
        steps=[
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )


def train_baseline(
    db: Session,
    dataset: Dataset,
    input_column: str,
    label_column: str,
    created_by: User,
    model_name: str = "tfidf_logreg",
) -> TrainingRun:
    """Train a baseline classifier on approved rows and persist a TrainingRun.

    Returns the completed (or failed) TrainingRun record with metrics.
    """
    run = TrainingRun(
        dataset_id=dataset.id,
        model_name=model_name,
        input_column=input_column,
        label_column=label_column,
        status=TrainingStatus.running,
        created_by=created_by.id,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    try:
        texts, labels = load_supervised_pairs(db, dataset.id, input_column, label_column)
        distinct_labels = set(labels)
        if len(texts) < 10:
            raise TrainingError(
                "Need at least 10 approved rows with both input and label values to train."
            )
        if len(distinct_labels) < 2:
            raise TrainingError("Need at least 2 distinct labels to train a classifier.")

        stratify = labels if all(labels.count(lbl) >= 2 for lbl in distinct_labels) else None
        x_train, x_test, y_train, y_test = train_test_split(
            texts, labels, test_size=0.2, random_state=42, stratify=stratify
        )

        pipeline = _build_pipeline()
        pipeline.fit(x_train, y_train)
        y_pred = pipeline.predict(x_test)
        metrics: dict[str, Any] = classification_metrics(list(y_test), list(y_pred))
        metrics["train_samples"] = len(x_train)
        metrics["test_samples"] = len(x_test)
        metrics["labels"] = sorted(distinct_labels)

        os.makedirs(settings.MODEL_DIR, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        model_path = os.path.join(
            settings.MODEL_DIR, f"dataset_{dataset.id}_{model_name}_{run.id}_{stamp}.joblib"
        )
        joblib.dump(pipeline, model_path)

        run.metrics_json = metrics
        run.model_path = model_path
        run.status = TrainingStatus.completed
    except TrainingError as exc:
        run.status = TrainingStatus.failed
        run.metrics_json = {"error": str(exc)}
    except Exception as exc:  # noqa: BLE001 - record failure, do not leak trace to client
        run.status = TrainingStatus.failed
        run.metrics_json = {"error": "Training failed unexpectedly"}
        # In a real deployment this would be logged with full context.
        _ = exc
    finally:
        db.commit()
        db.refresh(run)

    return run
