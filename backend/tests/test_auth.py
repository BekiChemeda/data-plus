"""Authentication endpoint tests."""
from __future__ import annotations

from tests.conftest import auth_header


def test_register_and_me(client):
    resp = client.post(
        "/api/auth/register",
        json={"full_name": "Jane Doe", "email": "jane@test.io", "password": "password123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == "jane@test.io"
    token = body["token"]["access_token"]

    me = client.get("/api/auth/me", headers=auth_header(token))
    assert me.status_code == 200
    assert me.json()["full_name"] == "Jane Doe"


def test_duplicate_email_conflict(client):
    payload = {"full_name": "Jane Doe", "email": "dup@test.io", "password": "password123"}
    client.post("/api/auth/register", json=payload)
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 409


def test_login_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={"full_name": "Jane", "email": "j2@test.io", "password": "password123"},
    )
    resp = client.post("/api/auth/login", data={"username": "j2@test.io", "password": "wrong"})
    assert resp.status_code == 401


def test_me_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401


def test_me_invalid_token(client):
    resp = client.get("/api/auth/me", headers=auth_header("not-a-real-token"))
    assert resp.status_code == 401
