"""Dataset column endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.columns.schemas import ColumnCreate, ColumnRead, ColumnUpdate
from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.core.permissions import can_manage_dataset, can_view_dataset
from app.database import get_db
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.models.column import DatasetColumn
from app.models.dataset import Dataset
from app.models.user import User
from app.schemas.common import Message

router = APIRouter(prefix="/datasets/{dataset_id}/columns", tags=["columns"])


def _get_column_or_404(db: Session, dataset_id: int, column_id: int) -> DatasetColumn:
    column = db.get(DatasetColumn, column_id)
    if column is None or column.dataset_id != dataset_id:
        raise NotFoundError("Column not found")
    return column


@router.get("", response_model=list[ColumnRead])
def list_columns(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_view_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view this dataset")
    stmt = (
        select(DatasetColumn)
        .where(DatasetColumn.dataset_id == dataset.id)
        .order_by(DatasetColumn.order_index)
    )
    return list(db.execute(stmt).scalars())


@router.post("", response_model=ColumnRead, status_code=status.HTTP_201_CREATED)
def create_column(
    payload: ColumnCreate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot modify this dataset's schema")

    exists = db.execute(
        select(DatasetColumn).where(
            DatasetColumn.dataset_id == dataset.id,
            DatasetColumn.name == payload.name,
        )
    ).scalar_one_or_none()
    if exists is not None:
        raise ConflictError(f"Column '{payload.name}' already exists")

    column = DatasetColumn(dataset_id=dataset.id, **payload.model_dump())
    db.add(column)
    db.commit()
    db.refresh(column)
    return column


@router.patch("/{column_id}", response_model=ColumnRead)
def update_column(
    column_id: int,
    payload: ColumnUpdate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot modify this dataset's schema")
    column = _get_column_or_404(db, dataset.id, column_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(column, field, value)
    db.commit()
    db.refresh(column)
    return column


@router.delete("/{column_id}", response_model=Message)
def delete_column(
    column_id: int,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Message:
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot modify this dataset's schema")
    column = _get_column_or_404(db, dataset.id, column_id)
    db.delete(column)
    db.commit()
    return Message(detail="Column deleted")
