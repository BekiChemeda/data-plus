"""Dataset and column endpoint tests."""
from __future__ import annotations

from tests.conftest import auth_header


def _create_dataset(client, token) -> int:
    resp = client.post(
        "/api/datasets",
        headers=auth_header(token),
        json={
            "name": "Translation Set",
            "description": "test",
            "task_type": "translation",
            "source_language": "Afaan Oromoo",
            "target_language": "Amharic",
            "visibility": "private",
        },
    )
    assert resp.status_code == 201
    return resp.json()["id"]


def test_create_and_list_dataset(client, owner_token):
    dataset_id = _create_dataset(client, owner_token)
    listing = client.get("/api/datasets", headers=auth_header(owner_token))
    assert listing.status_code == 200
    assert any(d["id"] == dataset_id for d in listing.json())


def test_create_dataset_requires_auth(client):
    resp = client.post("/api/datasets", json={"name": "X"})
    assert resp.status_code == 401


def test_add_columns(client, owner_token):
    dataset_id = _create_dataset(client, owner_token)
    resp = client.post(
        f"/api/datasets/{dataset_id}/columns",
        headers=auth_header(owner_token),
        json={
            "name": "afaan_oromo_text",
            "display_name": "Afaan Oromo Text",
            "data_type": "text",
            "is_required": True,
            "min_length": 5,
        },
    )
    assert resp.status_code == 201
    cols = client.get(
        f"/api/datasets/{dataset_id}/columns", headers=auth_header(owner_token)
    )
    assert len(cols.json()) == 1


def test_duplicate_column_conflict(client, owner_token):
    dataset_id = _create_dataset(client, owner_token)
    payload = {"name": "col", "display_name": "Col", "data_type": "text"}
    client.post(
        f"/api/datasets/{dataset_id}/columns", headers=auth_header(owner_token), json=payload
    )
    resp = client.post(
        f"/api/datasets/{dataset_id}/columns", headers=auth_header(owner_token), json=payload
    )
    assert resp.status_code == 409


def test_private_dataset_hidden_from_others(client, owner_token, contributor_token):
    dataset_id = _create_dataset(client, owner_token)
    resp = client.get(
        f"/api/datasets/{dataset_id}", headers=auth_header(contributor_token)
    )
    assert resp.status_code == 403


def test_contributor_cannot_add_columns(client, owner_token, contributor_token):
    dataset_id = _create_dataset(client, owner_token)
    resp = client.post(
        f"/api/datasets/{dataset_id}/columns",
        headers=auth_header(contributor_token),
        json={"name": "x", "display_name": "X", "data_type": "text"},
    )
    # Contributor is not a member of this private dataset -> forbidden.
    assert resp.status_code == 403
