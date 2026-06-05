"""Dataset business logic."""
from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.enums import Visibility
from app.datasets.schemas import DatasetCreate, DatasetUpdate
from app.models.dataset import Dataset
from app.models.member import DatasetMember
from app.models.user import User


def create_dataset(db: Session, payload: DatasetCreate, owner: User) -> Dataset:
    dataset = Dataset(**payload.model_dump(), owner_id=owner.id)
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


def list_visible_datasets(db: Session, user: User) -> list[Dataset]:
    """Datasets the user can see: owned, public, or where they are a member.

    Admins see everything.
    """
    from app.core.permissions import is_admin

    if is_admin(user):
        stmt = select(Dataset).order_by(Dataset.created_at.desc())
        return list(db.execute(stmt).scalars())

    member_subq = select(DatasetMember.dataset_id).where(DatasetMember.user_id == user.id)
    stmt = (
        select(Dataset)
        .where(
            or_(
                Dataset.owner_id == user.id,
                Dataset.visibility == Visibility.public,
                Dataset.id.in_(member_subq),
            )
        )
        .order_by(Dataset.created_at.desc())
    )
    return list(db.execute(stmt).scalars())


def update_dataset(db: Session, dataset: Dataset, payload: DatasetUpdate) -> Dataset:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(dataset, field, value)
    db.commit()
    db.refresh(dataset)
    return dataset


def delete_dataset(db: Session, dataset: Dataset) -> None:
    db.delete(dataset)
    db.commit()


def add_member(db: Session, dataset: Dataset, user_id: int, role) -> DatasetMember:
    existing = db.execute(
        select(DatasetMember).where(
            DatasetMember.dataset_id == dataset.id,
            DatasetMember.user_id == user_id,
        )
    ).scalar_one_or_none()
    if existing is not None:
        existing.role = role
        db.commit()
        db.refresh(existing)
        return existing

    member = DatasetMember(dataset_id=dataset.id, user_id=user_id, role=role)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def list_members(db: Session, dataset: Dataset) -> list[DatasetMember]:
    stmt = select(DatasetMember).where(DatasetMember.dataset_id == dataset.id)
    return list(db.execute(stmt).scalars())


def remove_member(db: Session, dataset: Dataset, member_id: int) -> bool:
    member = db.get(DatasetMember, member_id)
    if member is None or member.dataset_id != dataset.id:
        return False
    db.delete(member)
    db.commit()
    return True
