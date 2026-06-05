"""Dataset column Pydantic schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import DataType


class ColumnBase(BaseModel):
    name: str = Field(min_length=1, max_length=100, pattern=r"^[a-zA-Z][a-zA-Z0-9_]*$")
    display_name: str = Field(min_length=1, max_length=150)
    data_type: DataType = DataType.text
    is_required: bool = True
    min_length: int | None = Field(default=None, ge=0)
    max_length: int | None = Field(default=None, ge=1)
    regex_rule: str | None = Field(default=None, max_length=500)
    allowed_values: list[str] | None = None
    order_index: int = 0

    @field_validator("allowed_values")
    @classmethod
    def _non_empty_values(cls, value: list[str] | None) -> list[str] | None:
        if value is not None and len(value) == 0:
            return None
        return value


class ColumnCreate(ColumnBase):
    pass


class ColumnUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=150)
    data_type: DataType | None = None
    is_required: bool | None = None
    min_length: int | None = Field(default=None, ge=0)
    max_length: int | None = Field(default=None, ge=1)
    regex_rule: str | None = Field(default=None, max_length=500)
    allowed_values: list[str] | None = None
    order_index: int | None = None


class ColumnRead(ColumnBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    created_at: datetime
