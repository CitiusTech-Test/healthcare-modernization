"""Tests for the /api/v1/patients endpoints."""

import uuid

PATIENTS_URL = "/api/v1/patients"


def _make_patient(**overrides) -> dict:
    """Return a minimal valid patient payload, merging *overrides*."""
    data = {
        "mrn": "MRN-001",
        "first_name": "Jane",
        "last_name": "Doe",
        "date_of_birth": "1990-01-15",
        "gender": "female",
    }
    data.update(overrides)
    return data


# ── Create ──────────────────────────────────────────────────────────────

def test_create_patient(client):
    resp = client.post(PATIENTS_URL + "/", json=_make_patient())
    assert resp.status_code == 201
    body = resp.json()
    assert body["mrn"] == "MRN-001"
    assert body["first_name"] == "Jane"
    assert body["active"] is True
    assert "id" in body


def test_create_patient_duplicate_mrn(client):
    client.post(PATIENTS_URL + "/", json=_make_patient())
    resp = client.post(PATIENTS_URL + "/", json=_make_patient(first_name="John"))
    assert resp.status_code == 409
    assert "MRN already exists" in resp.json()["detail"]


# ── Read (single) ──────────────────────────────────────────────────────

def test_get_patient(client):
    created = client.post(PATIENTS_URL + "/", json=_make_patient()).json()
    resp = client.get(f"{PATIENTS_URL}/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["mrn"] == "MRN-001"


def test_get_patient_not_found(client):
    fake_id = str(uuid.uuid4())
    resp = client.get(f"{PATIENTS_URL}/{fake_id}")
    assert resp.status_code == 404


# ── List / search / filter ─────────────────────────────────────────────

def test_list_patients(client):
    client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-A"))
    client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-B", first_name="John"))
    resp = client.get(PATIENTS_URL + "/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_search_by_name(client):
    client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-A"))
    client.post(
        PATIENTS_URL + "/",
        json=_make_patient(mrn="MRN-B", first_name="Alice", last_name="Smith"),
    )
    resp = client.get(PATIENTS_URL + "/", params={"search": "alice"})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["first_name"] == "Alice"


def test_search_by_mrn(client):
    client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-UNIQUE"))
    client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-OTHER", first_name="Bob"))
    resp = client.get(PATIENTS_URL + "/", params={"search": "UNIQUE"})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["mrn"] == "MRN-UNIQUE"


def test_filter_by_active(client):
    p = client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-A")).json()
    client.patch(f"{PATIENTS_URL}/{p['id']}", json={"active": False})
    client.post(PATIENTS_URL + "/", json=_make_patient(mrn="MRN-B", first_name="Bob"))

    active = client.get(PATIENTS_URL + "/", params={"active": True}).json()
    inactive = client.get(PATIENTS_URL + "/", params={"active": False}).json()
    assert len(active) == 1
    assert len(inactive) == 1
    assert inactive[0]["id"] == p["id"]


# ── Pagination ─────────────────────────────────────────────────────────

def test_pagination_skip_limit(client):
    for i in range(5):
        client.post(
            PATIENTS_URL + "/",
            json=_make_patient(mrn=f"MRN-{i}", first_name=f"P{i}"),
        )
    page = client.get(PATIENTS_URL + "/", params={"skip": 2, "limit": 2}).json()
    assert len(page) == 2


# ── Update ─────────────────────────────────────────────────────────────

def test_update_patient(client):
    p = client.post(PATIENTS_URL + "/", json=_make_patient()).json()
    resp = client.patch(
        f"{PATIENTS_URL}/{p['id']}",
        json={"first_name": "Janet", "phone": "555-1234"},
    )
    assert resp.status_code == 200
    assert resp.json()["first_name"] == "Janet"
    assert resp.json()["phone"] == "555-1234"


def test_update_patient_not_found(client):
    fake_id = str(uuid.uuid4())
    resp = client.patch(f"{PATIENTS_URL}/{fake_id}", json={"first_name": "X"})
    assert resp.status_code == 404


# ── Delete ─────────────────────────────────────────────────────────────

def test_delete_patient(client):
    p = client.post(PATIENTS_URL + "/", json=_make_patient()).json()
    resp = client.delete(f"{PATIENTS_URL}/{p['id']}")
    assert resp.status_code == 204
    assert client.get(f"{PATIENTS_URL}/{p['id']}").status_code == 404


def test_delete_patient_not_found(client):
    fake_id = str(uuid.uuid4())
    resp = client.delete(f"{PATIENTS_URL}/{fake_id}")
    assert resp.status_code == 404
