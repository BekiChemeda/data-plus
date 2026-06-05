"""End-to-end tests: row submission, validation, review, and export."""
from __future__ import annotations

from tests.conftest import auth_header


def _setup_public_dataset(client, token) -> int:
    resp = client.post(
        "/api/datasets",
        headers=auth_header(token),
        json={
            "name": "Sentiment Set",
            "task_type": "sentiment_analysis",
            "visibility": "public",
        },
    )
    dataset_id = resp.json()["id"]
    client.post(
        f"/api/datasets/{dataset_id}/columns",
        headers=auth_header(token),
        json={"name": "text", "display_name": "Text", "data_type": "text", "min_length": 3},
    )
    client.post(
        f"/api/datasets/{dataset_id}/columns",
        headers=auth_header(token),
        json={
            "name": "label",
            "display_name": "Label",
            "data_type": "category",
            "allowed_values": ["positive", "negative"],
        },
    )
    return dataset_id


def test_submit_valid_row(client, owner_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    resp = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "great movie", "label": "positive"}},
    )
    assert resp.status_code == 201
    assert resp.json()["review_status"] == "pending"


def test_submit_invalid_row(client, owner_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    resp = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "x", "label": "maybe"}},
    )
    assert resp.status_code == 400
    detail = resp.json()["detail"]
    fields = {e["field"] for e in detail["errors"]}
    assert "text" in fields and "label" in fields


def test_contributor_can_submit_to_public(client, owner_token, contributor_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    resp = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(contributor_token),
        json={"values": {"text": "nice", "label": "positive"}},
    )
    assert resp.status_code == 201


def test_review_approve_and_reject(client, owner_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    r1 = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "good", "label": "positive"}},
    ).json()
    r2 = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "bad", "label": "negative"}},
    ).json()

    approve = client.post(
        f"/api/datasets/{dataset_id}/rows/{r1['id']}/approve",
        headers=auth_header(owner_token),
    )
    assert approve.status_code == 200
    assert approve.json()["review_status"] == "approved"

    reject = client.post(
        f"/api/datasets/{dataset_id}/rows/{r2['id']}/reject",
        headers=auth_header(owner_token),
        json={"reason": "Low quality"},
    )
    assert reject.status_code == 200
    assert reject.json()["review_status"] == "rejected"
    assert reject.json()["rejection_reason"] == "Low quality"


def test_contributor_cannot_review(client, owner_token, contributor_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    row = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(contributor_token),
        json={"values": {"text": "good", "label": "positive"}},
    ).json()
    resp = client.post(
        f"/api/datasets/{dataset_id}/rows/{row['id']}/approve",
        headers=auth_header(contributor_token),
    )
    assert resp.status_code == 403


def test_export_only_approved_rows(client, owner_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    approved = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "good", "label": "positive"}},
    ).json()
    client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "pending one", "label": "negative"}},
    )
    client.post(
        f"/api/datasets/{dataset_id}/rows/{approved['id']}/approve",
        headers=auth_header(owner_token),
    )

    csv_resp = client.get(
        f"/api/datasets/{dataset_id}/export/csv", headers=auth_header(owner_token)
    )
    assert csv_resp.status_code == 200
    csv_text = csv_resp.text
    assert "text,label" in csv_text
    assert "good" in csv_text
    assert "pending one" not in csv_text

    jsonl_resp = client.get(
        f"/api/datasets/{dataset_id}/export/jsonl", headers=auth_header(owner_token)
    )
    assert jsonl_resp.status_code == 200
    assert "good" in jsonl_resp.text
    assert "pending one" not in jsonl_resp.text


def test_stats_endpoint(client, owner_token):
    dataset_id = _setup_public_dataset(client, owner_token)
    row = client.post(
        f"/api/datasets/{dataset_id}/rows",
        headers=auth_header(owner_token),
        json={"values": {"text": "good", "label": "positive"}},
    ).json()
    client.post(
        f"/api/datasets/{dataset_id}/rows/{row['id']}/approve",
        headers=auth_header(owner_token),
    )
    stats = client.get(
        f"/api/datasets/{dataset_id}/stats", headers=auth_header(owner_token)
    ).json()
    assert stats["total_rows"] == 1
    assert stats["approved_rows"] == 1
    assert stats["columns"] == 2
    assert stats["contributors"] == 1
