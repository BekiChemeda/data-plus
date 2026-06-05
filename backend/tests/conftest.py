"""Pytest fixtures: isolated in-memory SQLite database and authenticated clients."""
from __future__ import annotations

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  ensure models are registered
from app.core.enums import GlobalRole
from app.core.security import hash_password
from app.database import Base, get_db
from app.main import app
from app.models.user import User

# A single shared in-memory SQLite connection for the whole test session.
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(autouse=True)
def _setup_db() -> Generator[None, None, None]:
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _register_and_login(client: TestClient, email: str, password: str, name: str) -> str:
    client.post(
        "/api/auth/register",
        json={"full_name": name, "email": email, "password": password},
    )
    resp = client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
    )
    return resp.json()["access_token"]


@pytest.fixture
def owner_token(client: TestClient) -> str:
    return _register_and_login(client, "owner@test.io", "password123", "Owner User")


@pytest.fixture
def contributor_token(client: TestClient) -> str:
    return _register_and_login(client, "contrib@test.io", "password123", "Contributor User")


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
