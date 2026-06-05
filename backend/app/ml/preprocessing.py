"""Preprocessing helpers for ML training over dataset rows."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import ReviewStatus
from app.models.row import DatasetRow


def load_supervised_pairs(
    db: Session, dataset_id: int, input_column: str, label_column: str
) -> tuple[list[str], list[str]]:
    """Load (text, label) pairs from approved rows for supervised training.

    Rows missing either the input or label value are skipped.
    """
    stmt = select(DatasetRow.values_json).where(
        DatasetRow.dataset_id == dataset_id,
        DatasetRow.review_status == ReviewStatus.approved,
    )
    texts: list[str] = []
    labels: list[str] = []
    for values in db.execute(stmt).scalars():
        text = values.get(input_column)
        label = values.get(label_column)
        if text in (None, "") or label in (None, ""):
            continue
        texts.append(str(text))
        labels.append(str(label))
    return texts, labels
