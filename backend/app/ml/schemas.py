"""ML / training run schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import TrainingStatus


class TrainRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    input_column: str = Field(min_length=1)
    label_column: str = Field(min_length=1)
    model_name: str = Field(default="tfidf_logreg", max_length=150)


class TrainingRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())

    id: int
    dataset_id: int
    model_name: str
    input_column: str
    label_column: str
    metrics_json: dict[str, Any] | None
    model_path: str | None
    status: TrainingStatus
    created_by: int | None
    created_at: datetime
