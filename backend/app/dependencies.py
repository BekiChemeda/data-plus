"""Shared FastAPI dependencies: auth, current user, role checks, dataset loading."""
from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.core.enums import GlobalRole
from app.core.exceptions import ForbiddenError, NotFoundError, UnauthorizedError
from app.core.security import decode_access_token
from app.database import get_db
from app.models.dataset import Dataset
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_access_token(token)
    if payload is None or payload.get("sub") is None:
        raise UnauthorizedError("Invalid or expired token")
    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise UnauthorizedError("Invalid token subject")

    user = db.get(User, user_id)
    if user is None:
        raise UnauthorizedError("User not found")
    return user


def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_active:
        raise ForbiddenError("Inactive user account")
    return user


def require_global_role(*roles: GlobalRole) -> Callable[[User], User]:
    """Dependency factory enforcing one of the given global roles (admin always allowed)."""

    def checker(user: User = Depends(get_current_active_user)) -> User:
        if user.global_role == GlobalRole.admin or user.global_role in roles:
            return user
        raise ForbiddenError("Insufficient role for this action")

    return checker


def get_dataset_or_404(dataset_id: int, db: Session = Depends(get_db)) -> Dataset:
    dataset = db.get(Dataset, dataset_id)
    if dataset is None:
        raise NotFoundError("Dataset not found")
    return dataset
