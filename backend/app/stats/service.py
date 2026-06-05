"""Dataset statistics computation."""
from __future__ import annotations

from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.core.enums import ReviewStatus
from app.models.column import DatasetColumn
from app.models.dataset import Dataset
from app.models.row import DatasetRow
from app.stats.schemas import ColumnCompleteness, DatasetStats


def compute_stats(db: Session, dataset: Dataset) -> DatasetStats:
    base = select(func.count()).select_from(DatasetRow).where(DatasetRow.dataset_id == dataset.id)
    total = db.execute(base).scalar_one()

    def count_status(status: ReviewStatus) -> int:
        return db.execute(base.where(DatasetRow.review_status == status)).scalar_one()

    pending = count_status(ReviewStatus.pending)
    approved = count_status(ReviewStatus.approved)
    rejected = count_status(ReviewStatus.rejected)

    contributors = db.execute(
        select(func.count(distinct(DatasetRow.submitted_by))).where(
            DatasetRow.dataset_id == dataset.id,
            DatasetRow.submitted_by.is_not(None),
        )
    ).scalar_one()

    columns = list(
        db.execute(
            select(DatasetColumn).where(DatasetColumn.dataset_id == dataset.id)
        ).scalars()
    )

    # Column completeness: percentage of rows that have a non-empty value.
    completeness: list[ColumnCompleteness] = []
    if total > 0:
        rows = list(
            db.execute(
                select(DatasetRow.values_json).where(DatasetRow.dataset_id == dataset.id)
            ).scalars()
        )
        for col in columns:
            filled = sum(
                1
                for values in rows
                if values.get(col.name) not in (None, "")
            )
            completeness.append(
                ColumnCompleteness(
                    column=col.name,
                    completeness_percent=round(filled / total * 100, 2),
                )
            )
    else:
        completeness = [
            ColumnCompleteness(column=col.name, completeness_percent=0.0) for col in columns
        ]

    return DatasetStats(
        dataset_id=dataset.id,
        total_rows=total,
        pending_rows=pending,
        approved_rows=approved,
        rejected_rows=rejected,
        contributors=contributors,
        columns=len(columns),
        column_completeness=completeness,
        created_at=dataset.created_at,
    )
