"""Dataset statistics schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ColumnCompleteness(BaseModel):
    column: str
    completeness_percent: float


class DatasetStats(BaseModel):
    dataset_id: int
    total_rows: int
    pending_rows: int
    approved_rows: int
    rejected_rows: int
    contributors: int
    columns: int
    column_completeness: list[ColumnCompleteness]
    created_at: datetime
