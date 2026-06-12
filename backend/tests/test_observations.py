"""Tests for the /api/v1/observations endpoints."""

import uuid

OBSERVATIONS_URL = "/api/v1/observations"
PATIENTS_URL = "/api/v1/patients"


def _create_patient(client, mrn="MRN-001") -> dict:
    return client.post(
        PATIENTS_URL + "/",
        json={
            "mrn": mrn,
            "first_name": "Jane",
            "last_name": "Doe",
            "date_of_birth": "1990-01-15",
            "gender": "female",
        },
    ).json()


def _make_observation(patient_id: str, **overrides) -> dict:
    data = {
        "patient_id": patient_id,
        "code": "8867-4",
        "display_name": "Heart rate",
        "value": 72.0,
        "unit": "bpm",
    }
    data.update(overrides)
    return data


# ── Create ──────────────────────────────────────────────────────────────

def test_create_observation(client):
    patient = _create_patient(client)
    resp = client.post(
        OBSERVATIONS_URL + "/",
        json=_make_observation(patient["id"]),
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["code"] == "8867-4"
    assert body["value"] == 72.0
    assert body["status"] == "final"


def test_create_observation_invalid_patient(client):
    resp = client.post(
        OBSERVATIONS_URL + "/",
        json=_make_observation(str(uuid.uuid4())),
    )
    assert resp.status_code == 404
    assert "Patient not found" in resp.json()["detail"]


# ── Read ────────────────────────────────────────────────────────────────

def test_get_observation(client):
    patient = _create_patient(client)
    created = client.post(
        OBSERVATIONS_URL + "/",
        json=_make_observation(patient["id"]),
    ).json()
    resp = client.get(f"{OBSERVATIONS_URL}/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["code"] == "8867-4"


def test_get_observation_not_found(client):
    resp = client.get(f"{OBSERVATIONS_URL}/{uuid.uuid4()}")
    assert resp.status_code == 404


# ── List / filter ──────────────────────────────────────────────────────

def test_list_observations(client):
    patient = _create_patient(client)
    client.post(OBSERVATIONS_URL + "/", json=_make_observation(patient["id"]))
    client.post(
        OBSERVATIONS_URL + "/",
        json=_make_observation(patient["id"], code="8480-6", display_name="Systolic BP"),
    )
    resp = client.get(OBSERVATIONS_URL + "/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_filter_by_patient_id(client):
    p1 = _create_patient(client, mrn="MRN-A")
    p2 = _create_patient(client, mrn="MRN-B")
    client.post(OBSERVATIONS_URL + "/", json=_make_observation(p1["id"]))
    client.post(OBSERVATIONS_URL + "/", json=_make_observation(p2["id"]))
    resp = client.get(OBSERVATIONS_URL + "/", params={"patient_id": p1["id"]})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["patient_id"] == p1["id"]


def test_filter_by_code(client):
    patient = _create_patient(client)
    client.post(OBSERVATIONS_URL + "/", json=_make_observation(patient["id"]))
    client.post(
        OBSERVATIONS_URL + "/",
        json=_make_observation(patient["id"], code="8480-6", display_name="Systolic BP"),
    )
    resp = client.get(OBSERVATIONS_URL + "/", params={"code": "8480-6"})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["display_name"] == "Systolic BP"


def test_create_observation_with_value_string(client):
    patient = _create_patient(client)
    resp = client.post(
        OBSERVATIONS_URL + "/",
        json=_make_observation(
            patient["id"],
            code="LP6464-4",
            display_name="Blood type",
            value=None,
            value_string="A+",
            unit=None,
        ),
    )
    assert resp.status_code == 201
    assert resp.json()["value_string"] == "A+"
