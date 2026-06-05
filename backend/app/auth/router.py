"""Authentication endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.schemas import RegisterResponse, Token
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.users.schemas import UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> RegisterResponse:
    user = service.register_user(db, payload)
    token = Token(access_token=service.issue_token(user))
    return RegisterResponse(user=UserRead.model_validate(user), token=token)


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    """OAuth2-compatible login. The `username` field carries the email address."""
    user = service.authenticate_user(db, form_data.username, form_data.password)
    return Token(access_token=service.issue_token(user))


@router.get("/me", response_model=UserRead)
def read_me(current_user: User = Depends(get_current_active_user)) -> User:
    return current_user
