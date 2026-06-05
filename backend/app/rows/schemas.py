"""Row Pydantic schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import ReviewStatus


class RowCreate(BaseModel):
    values: dict[str, Any] = Field(description="Mapping of column name -> value")


class RowUpdate(BaseModel):
    values: dict[str, Any]


class RowRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    values_json: dict[str, Any]
    submitted_by: int | None
    review_status: ReviewStatus
    rejection_reason: str | None
    reviewed_by: int | None
    reviewed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class RejectRequest(BaseModel):
    reason: str = Field(min_length=1, max_length=1000)


class BulkUploadResult(BaseModel):
    total_rows: int
    valid_rows: int
    invalid_rows: int
    created_row_ids: list[int]
    errors: list[dict[str, Any]]
