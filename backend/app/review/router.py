"""Review workflow endpoints: approve / reject submitted rows."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.enums import ReviewStatus
from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.permissions import can_review_dataset
from app.database import get_db
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.models.dataset import Dataset
from app.models.row import DatasetRow
from app.models.user import User
from app.rows.schemas import RejectRequest, RowRead

router = APIRouter(prefix="/datasets/{dataset_id}/rows/{row_id}", tags=["review"])


def _get_row_or_404(db: Session, dataset_id: int, row_id: int) -> DatasetRow:
    row = db.get(DatasetRow, row_id)
    if row is None or row.dataset_id != dataset_id:
        raise NotFoundError("Row not found")
    return row


@router.post("/approve", response_model=RowRead)
def approve_row(
    row_id: int,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_review_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot review rows for this dataset")
    row = _get_row_or_404(db, dataset.id, row_id)
    row.review_status = ReviewStatus.approved
    row.rejection_reason = None
    row.reviewed_by = current_user.id
    row.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return row


@router.post("/reject", response_model=RowRead)
def reject_row(
    row_id: int,
    payload: RejectRequest,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_review_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot review rows for this dataset")
    row = _get_row_or_404(db, dataset.id, row_id)
    row.review_status = ReviewStatus.rejected
    row.rejection_reason = payload.reason
    row.reviewed_by = current_user.id
    row.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return row
