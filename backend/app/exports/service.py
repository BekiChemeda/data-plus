"""Export approved rows as CSV or JSONL."""
from __future__ import annotations

import csv
import io
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import ReviewStatus
from app.models.column import DatasetColumn
from app.models.dataset import Dataset
from app.models.row import DatasetRow


def _approved_rows(db: Session, dataset_id: int) -> list[DatasetRow]:
    stmt = (
        select(DatasetRow)
        .where(
            DatasetRow.dataset_id == dataset_id,
            DatasetRow.review_status == ReviewStatus.approved,
        )
        .order_by(DatasetRow.created_at)
    )
    return list(db.execute(stmt).scalars())


def _ordered_column_names(db: Session, dataset_id: int) -> list[str]:
    stmt = (
        select(DatasetColumn.name)
        .where(DatasetColumn.dataset_id == dataset_id)
        .order_by(DatasetColumn.order_index)
    )
    return list(db.execute(stmt).scalars())


def export_csv(db: Session, dataset: Dataset) -> tuple[str, int]:
    """Return (csv_text, row_count) for approved rows."""
    columns = _ordered_column_names(db, dataset.id)
    rows = _approved_rows(db, dataset.id)

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({name: row.values_json.get(name, "") for name in columns})
    return buffer.getvalue(), len(rows)


def export_jsonl(db: Session, dataset: Dataset) -> tuple[str, int]:
    """Return (jsonl_text, row_count) for approved rows."""
    columns = _ordered_column_names(db, dataset.id)
    rows = _approved_rows(db, dataset.id)

    lines = []
    for row in rows:
        record = {name: row.values_json.get(name) for name in columns}
        lines.append(json.dumps(record, ensure_ascii=False))
    return "\n".join(lines) + ("\n" if lines else ""), len(rows)
