"""Dataset statistics endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError
from app.core.permissions import can_view_dataset
from app.database import get_db
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.models.dataset import Dataset
from app.models.user import User
from app.stats import service
from app.stats.schemas import DatasetStats

router = APIRouter(prefix="/datasets/{dataset_id}/stats", tags=["stats"])


@router.get("", response_model=DatasetStats)
def get_stats(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> DatasetStats:
    if not can_view_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view this dataset")
    return service.compute_stats(db, dataset)
