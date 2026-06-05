"""Authorization helpers for dataset-scoped actions.

Permission rules (combining global role and per-dataset membership):

* Admin can manage all datasets and users.
* Dataset Owner can manage their datasets, columns, members, reviews, exports.
* Reviewer can approve/reject rows for assigned datasets.
* Contributor can submit rows to public or assigned datasets.
* Viewer can view public datasets and metadata.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import DatasetRole, GlobalRole, Visibility
from app.models.dataset import Dataset
from app.models.member import DatasetMember
from app.models.user import User


def is_admin(user: User) -> bool:
    return user.global_role == GlobalRole.admin


def get_member_role(db: Session, dataset_id: int, user_id: int) -> DatasetRole | None:
    """Return the user's per-dataset role, or None if not a member."""
    stmt = select(DatasetMember.role).where(
        DatasetMember.dataset_id == dataset_id,
        DatasetMember.user_id == user_id,
    )
    return db.execute(stmt).scalar_one_or_none()


def can_view_dataset(db: Session, dataset: Dataset, user: User) -> bool:
    if is_admin(user) or dataset.owner_id == user.id:
        return True
    if dataset.visibility == Visibility.public:
        return True
    return get_member_role(db, dataset.id, user.id) is not None


def can_manage_dataset(db: Session, dataset: Dataset, user: User) -> bool:
    """Owner-level actions: edit dataset, manage columns/members, export, delete."""
    if is_admin(user) or dataset.owner_id == user.id:
        return True
    return get_member_role(db, dataset.id, user.id) == DatasetRole.owner


def can_review_dataset(db: Session, dataset: Dataset, user: User) -> bool:
    """Approve / reject rows."""
    if can_manage_dataset(db, dataset, user):
        return True
    return get_member_role(db, dataset.id, user.id) == DatasetRole.reviewer


def can_contribute_dataset(db: Session, dataset: Dataset, user: User) -> bool:
    """Submit rows: owners, members (contributor+), or anyone on a public dataset."""
    if can_manage_dataset(db, dataset, user):
        return True
    if dataset.visibility == Visibility.public:
        return True
    role = get_member_role(db, dataset.id, user.id)
    return role in {DatasetRole.contributor, DatasetRole.reviewer}
