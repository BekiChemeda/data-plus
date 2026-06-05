"""Authentication schemas."""
from __future__ import annotations

from pydantic import BaseModel

from app.users.schemas import UserRead


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterResponse(BaseModel):
    user: UserRead
    token: Token
