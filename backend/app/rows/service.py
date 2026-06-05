"""Row business logic: creation, listing, bulk upload."""
from __future__ import annotations

import csv
import io
from typing import Any

from sqlalchemy import String, cast, func, select
from sqlalchemy.orm import Session

from app.core.enums import DataType, ReviewStatus
from app.models.column import DatasetColumn
from app.models.dataset import Dataset
from app.models.row import DatasetRow
from app.models.user import User
from app.rows.schemas import BulkUploadResult
from app.rows.validation import validate_row
from app.utils.pagination import PageParams, total_pages


def get_columns(db: Session, dataset_id: int) -> list[DatasetColumn]:
    stmt = (
        select(DatasetColumn)
        .where(DatasetColumn.dataset_id == dataset_id)
        .order_by(DatasetColumn.order_index)
    )
    return list(db.execute(stmt).scalars())


def _coerce_for_storage(columns: list[DatasetColumn], values: dict[str, Any]) -> dict[str, Any]:
    """Normalize values for storage (e.g. cast numeric strings to numbers)."""
    by_name = {c.name: c for c in columns}
    cleaned: dict[str, Any] = {}
    for key, value in values.items():
        column = by_name.get(key)
        if column is None:
            cleaned[key] = value
            continue
        if column.data_type == DataType.number and isinstance(value, str):
            try:
                num = float(value)
                cleaned[key] = int(num) if num.is_integer() else num
            except ValueError:
                cleaned[key] = value
        else:
            cleaned[key] = value
    return cleaned


def create_row(
    db: Session, dataset: Dataset, values: dict[str, Any], submitter: User
) -> DatasetRow:
    columns = get_columns(db, dataset.id)
    cleaned = _coerce_for_storage(columns, values)
    row = DatasetRow(
        dataset_id=dataset.id,
        values_json=cleaned,
        submitted_by=submitter.id,
        review_status=ReviewStatus.pending,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_rows(
    db: Session,
    dataset_id: int,
    page: PageParams,
    status: ReviewStatus | None = None,
    search: str | None = None,
) -> tuple[list[DatasetRow], int, int]:
    filters = [DatasetRow.dataset_id == dataset_id]
    if status is not None:
        filters.append(DatasetRow.review_status == status)
    if search:
        # Cast the JSONB blob to text and do a case-insensitive contains search.
        filters.append(cast(DatasetRow.values_json, String).ilike(f"%{search}%"))

    count_stmt = select(func.count()).select_from(DatasetRow).where(*filters)
    total = db.execute(count_stmt).scalar_one()

    stmt = (
        select(DatasetRow)
        .where(*filters)
        .order_by(DatasetRow.created_at.desc())
        .offset(page.offset)
        .limit(page.limit)
    )
    rows = list(db.execute(stmt).scalars())

    return rows, total, total_pages(total, page.page_size)


def update_row(db: Session, row: DatasetRow, values: dict[str, Any]) -> DatasetRow:
    columns = get_columns(db, row.dataset_id)
    row.values_json = _coerce_for_storage(columns, values)
    # Editing a row resets it to pending so it is re-reviewed.
    row.review_status = ReviewStatus.pending
    row.rejection_reason = None
    row.reviewed_by = None
    row.reviewed_at = None
    db.commit()
    db.refresh(row)
    return row


def bulk_upload_csv(
    db: Session, dataset: Dataset, raw_csv: bytes, submitter: User
) -> BulkUploadResult:
    """Parse a CSV upload, validate each row, and insert valid rows."""
    columns = get_columns(db, dataset.id)
    column_names = {c.name for c in columns}

    text = raw_csv.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    headers = set(reader.fieldnames or [])

    errors: list[dict[str, Any]] = []
    created_ids: list[int] = []
    total = 0
    valid = 0

    unknown_headers = headers - column_names
    if unknown_headers:
        errors.append(
            {
                "row": 0,
                "errors": [
                    {
                        "field": h,
                        "message": "CSV header does not match any dataset column",
                    }
                    for h in sorted(unknown_headers)
                ],
            }
        )

    for index, raw_row in enumerate(reader, start=1):
        total += 1
        # Drop empty string values so required-field checks behave correctly.
        values = {k: v for k, v in raw_row.items() if v is not None and v != ""}
        result = validate_row(columns, values)
        if not result.valid:
            errors.append(
                {"row": index, "errors": [e.model_dump() for e in result.errors]}
            )
            continue

        cleaned = _coerce_for_storage(columns, values)
        row = DatasetRow(
            dataset_id=dataset.id,
            values_json=cleaned,
            submitted_by=submitter.id,
            review_status=ReviewStatus.pending,
        )
        db.add(row)
        db.flush()  # assign id without committing each row individually
        created_ids.append(row.id)
        valid += 1

    db.commit()

    return BulkUploadResult(
        total_rows=total,
        valid_rows=valid,
        invalid_rows=total - valid,
        created_row_ids=created_ids,
        errors=errors,
    )
