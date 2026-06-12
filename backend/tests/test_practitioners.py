"""Tests for the /api/v1/practitioners endpoints."""

import uuid

PRACTITIONERS_URL = "/api/v1/practitioners"


def _make_practitioner(**overrides) -> dict:
    data = {
        "npi": "1234567890",
        "first_name": "Alice",
        "last_name": "Smith",
        "specialty": "Cardiology",
    }
    data.update(overrides)
    return data


# ── Create ──────────────────────────────────────────────────────────────

def test_create_practitioner(client):
    resp = client.post(PRACTITIONERS_URL + "/", json=_make_practitioner())
    assert resp.status_code == 201
    body = resp.json()
    assert body["npi"] == "1234567890"
    assert body["specialty"] == "Cardiology"
    assert body["active"] is True


def test_create_practitioner_duplicate_npi(client):
    client.post(PRACTITIONERS_URL + "/", json=_make_practitioner())
    resp = client.post(
        PRACTITIONERS_URL + "/",
        json=_make_practitioner(first_name="Bob"),
    )
    assert resp.status_code == 409
    assert "NPI already exists" in resp.json()["detail"]


# ── Read ────────────────────────────────────────────────────────────────

def test_get_practitioner(client):
    created = client.post(
        PRACTITIONERS_URL + "/", json=_make_practitioner()
    ).json()
    resp = client.get(f"{PRACTITIONERS_URL}/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["npi"] == "1234567890"


def test_get_practitioner_not_found(client):
    fake_id = str(uuid.uuid4())
    resp = client.get(f"{PRACTITIONERS_URL}/{fake_id}")
    assert resp.status_code == 404


# ── List / filter ──────────────────────────────────────────────────────

def test_list_practitioners(client):
    client.post(PRACTITIONERS_URL + "/", json=_make_practitioner(npi="1111111111"))
    client.post(
        PRACTITIONERS_URL + "/",
        json=_make_practitioner(npi="2222222222", specialty="Neurology"),
    )
    resp = client.get(PRACTITIONERS_URL + "/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_filter_by_specialty(client):
    client.post(PRACTITIONERS_URL + "/", json=_make_practitioner(npi="1111111111"))
    client.post(
        PRACTITIONERS_URL + "/",
        json=_make_practitioner(npi="2222222222", specialty="Neurology"),
    )
    resp = client.get(PRACTITIONERS_URL + "/", params={"specialty": "neuro"})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["specialty"] == "Neurology"


# ── Update ──────────────────────────────────────────────────────────────

def test_update_practitioner(client):
    p = client.post(PRACTITIONERS_URL + "/", json=_make_practitioner()).json()
    resp = client.patch(
        f"{PRACTITIONERS_URL}/{p['id']}",
        json={"department": "Cardiac Surgery", "phone": "555-9999"},
    )
    assert resp.status_code == 200
    assert resp.json()["department"] == "Cardiac Surgery"


def test_update_practitioner_not_found(client):
    fake_id = str(uuid.uuid4())
    resp = client.patch(f"{PRACTITIONERS_URL}/{fake_id}", json={"phone": "000"})
    assert resp.status_code == 404
