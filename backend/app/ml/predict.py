"""Inference helpers for trained model artifacts."""
from __future__ import annotations

import os

import joblib


def load_model(model_path: str):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model artifact not found: {model_path}")
    return joblib.load(model_path)


def predict(model_path: str, texts: list[str]) -> list[str]:
    """Predict labels for a batch of texts using a saved pipeline."""
    pipeline = load_model(model_path)
    return [str(label) for label in pipeline.predict(texts)]
