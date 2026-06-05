"""Dataset and dataset-member Pydantic schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import DatasetRole, DatasetStatus, TaskType, Visibility


class DatasetBase(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str | None = None
    task_type: TaskType = TaskType.other
    source_language: str | None = Field(default=None, max_length=100)
    target_language: str | None = Field(default=None, max_length=100)
    visibility: Visibility = Visibility.private


class DatasetCreate(DatasetBase):
    pass


class DatasetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    task_type: TaskType | None = None
    source_language: str | None = Field(default=None, max_length=100)
    target_language: str | None = Field(default=None, max_length=100)
    visibility: Visibility | None = None
    status: DatasetStatus | None = None


class DatasetRead(DatasetBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: DatasetStatus
    owner_id: int
    created_at: datetime
    updated_at: datetime


class MemberCreate(BaseModel):
    user_id: int
    role: DatasetRole = DatasetRole.contributor


class MemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    user_id: int
    role: DatasetRole
    created_at: datetime
