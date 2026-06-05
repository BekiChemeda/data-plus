"""Dataset management endpoints (including membership management)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.permissions import can_manage_dataset, can_view_dataset
from app.database import get_db
from app.datasets import service
from app.datasets.schemas import (
    DatasetCreate,
    DatasetRead,
    DatasetUpdate,
    MemberCreate,
    MemberRead,
)
from app.dependencies import get_current_active_user, get_dataset_or_404
from app.models.dataset import Dataset
from app.models.user import User
from app.schemas.common import Message

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.post("", response_model=DatasetRead, status_code=status.HTTP_201_CREATED)
def create_dataset(
    payload: DatasetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Dataset:
    return service.create_dataset(db, payload, current_user)


@router.get("", response_model=list[DatasetRead])
def list_datasets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[Dataset]:
    return service.list_visible_datasets(db, current_user)


@router.get("/{dataset_id}", response_model=DatasetRead)
def get_dataset(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Dataset:
    if not can_view_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view this dataset")
    return dataset


@router.patch("/{dataset_id}", response_model=DatasetRead)
def update_dataset(
    payload: DatasetUpdate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Dataset:
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot modify this dataset")
    return service.update_dataset(db, dataset, payload)


@router.delete("/{dataset_id}", response_model=Message)
def delete_dataset(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Message:
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot delete this dataset")
    service.delete_dataset(db, dataset)
    return Message(detail="Dataset deleted")


# --- Membership management ---


@router.get("/{dataset_id}/members", response_model=list[MemberRead])
def list_members(
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot view members of this dataset")
    return service.list_members(db, dataset)


@router.post("/{dataset_id}/members", response_model=MemberRead, status_code=status.HTTP_201_CREATED)
def add_member(
    payload: MemberCreate,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot manage members of this dataset")
    if db.get(User, payload.user_id) is None:
        raise NotFoundError("Target user not found")
    return service.add_member(db, dataset, payload.user_id, payload.role)


@router.delete("/{dataset_id}/members/{member_id}", response_model=Message)
def remove_member(
    member_id: int,
    dataset: Dataset = Depends(get_dataset_or_404),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Message:
    if not can_manage_dataset(db, dataset, current_user):
        raise ForbiddenError("You cannot manage members of this dataset")
    if not service.remove_member(db, dataset, member_id):
        raise NotFoundError("Member not found")
    return Message(detail="Member removed")
