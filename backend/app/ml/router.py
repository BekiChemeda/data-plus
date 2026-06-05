"""Training endpoints for the baseline ML pipeline."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ForbiddenError
from app.core.permissions import can_manage_dataset
from app.database import get_db
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.ml import train as train_module
from app.ml.schemas import TrainingRunRead, TrainRequest
from app.models.column import DatasetColumn
from app.models.dataset import Dataset
from app.models.training_run import TrainingRun
from app.models.user import User

router = APIRouter(prefix="/datasets/{dataset_id}/training", tags=["ml"])


@router.get("", response_model=list[TrainingRunRead])
def list_training_runs(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view training runs for this dataset")
    stmt = (
        select(TrainingRun)
        .where(TrainingRun.dataset_id == dataset.id)
        .order_by(TrainingRun.created_at.desc())
    )
    return list(db.execute(stmt).scalars())


@router.post("", response_model=TrainingRunRead, status_code=status.HTTP_201_CREATED)
def train(
    payload: TrainRequest,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot train models on this dataset")

    column_names = set(
        db.execute(
            select(DatasetColumn.name).where(DatasetColumn.dataset_id == dataset.id)
        ).scalars()
    )
    for col in (payload.input_column, payload.label_column):
        if col not in column_names:
            raise BadRequestError(f"Column '{col}' does not exist in this dataset")

    return train_module.train_baseline(
        db,
        dataset,
        input_column=payload.input_column,
        label_column=payload.label_column,
        created_by=current_user,
        model_name=payload.model_name,
    )
