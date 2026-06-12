"""Tests for the /api/v1/appointments endpoints."""

import uuid
from datetime import datetime, timezone

APPOINTMENTS_URL = "/api/v1/appointments"
PATIENTS_URL = "/api/v1/patients"
PRACTITIONERS_URL = "/api/v1/practitioners"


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


def _create_practitioner(client, npi="1234567890") -> dict:
    return client.post(
        PRACTITIONERS_URL + "/",
        json={
            "npi": npi,
            "first_name": "Alice",
            "last_name": "Smith",
            "specialty": "Cardiology",
        },
    ).json()


def _make_appointment(patient_id: str, practitioner_id: str, **overrides) -> dict:
    data = {
        "patient_id": patient_id,
        "practitioner_id": practitioner_id,
        "scheduled_at": datetime(2026, 7, 1, 10, 0, tzinfo=timezone.utc).isoformat(),
        "appointment_type": "routine-checkup",
    }
    data.update(overrides)
    return data


# ── Create ──────────────────────────────────────────────────────────────

def test_create_appointment(client):
    patient = _create_patient(client)
    practitioner = _create_practitioner(client)
    resp = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], practitioner["id"]),
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "scheduled"
    assert body["appointment_type"] == "routine-checkup"


def test_create_appointment_invalid_patient(client):
    practitioner = _create_practitioner(client)
    resp = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(str(uuid.uuid4()), practitioner["id"]),
    )
    assert resp.status_code == 404
    assert "Patient not found" in resp.json()["detail"]


def test_create_appointment_invalid_practitioner(client):
    patient = _create_patient(client)
    resp = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], str(uuid.uuid4())),
    )
    assert resp.status_code == 404
    assert "Practitioner not found" in resp.json()["detail"]


# ── Read ────────────────────────────────────────────────────────────────

def test_get_appointment(client):
    patient = _create_patient(client)
    practitioner = _create_practitioner(client)
    created = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], practitioner["id"]),
    ).json()
    resp = client.get(f"{APPOINTMENTS_URL}/{created['id']}")
    assert resp.status_code == 200


def test_get_appointment_not_found(client):
    resp = client.get(f"{APPOINTMENTS_URL}/{uuid.uuid4()}")
    assert resp.status_code == 404


# ── Update / status validation ─────────────────────────────────────────

def test_update_appointment_valid_status(client):
    patient = _create_patient(client)
    practitioner = _create_practitioner(client)
    appt = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], practitioner["id"]),
    ).json()
    resp = client.patch(
        f"{APPOINTMENTS_URL}/{appt['id']}", json={"status": "confirmed"}
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "confirmed"


def test_update_appointment_invalid_status(client):
    patient = _create_patient(client)
    practitioner = _create_practitioner(client)
    appt = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], practitioner["id"]),
    ).json()
    resp = client.patch(
        f"{APPOINTMENTS_URL}/{appt['id']}", json={"status": "invalid-status"}
    )
    assert resp.status_code == 400
    assert "Invalid status" in resp.json()["detail"]


def test_update_appointment_not_found(client):
    resp = client.patch(
        f"{APPOINTMENTS_URL}/{uuid.uuid4()}", json={"status": "confirmed"}
    )
    assert resp.status_code == 404


# ── List / filter ──────────────────────────────────────────────────────

def test_list_appointments(client):
    patient = _create_patient(client)
    practitioner = _create_practitioner(client)
    client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], practitioner["id"]),
    )
    resp = client.get(APPOINTMENTS_URL + "/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_filter_by_patient_id(client):
    p1 = _create_patient(client, mrn="MRN-A")
    p2 = _create_patient(client, mrn="MRN-B")
    prac = _create_practitioner(client)
    client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(p1["id"], prac["id"]),
    )
    client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(p2["id"], prac["id"]),
    )
    resp = client.get(APPOINTMENTS_URL + "/", params={"patient_id": p1["id"]})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["patient_id"] == p1["id"]


def test_filter_by_practitioner_id(client):
    patient = _create_patient(client)
    prac1 = _create_practitioner(client, npi="1111111111")
    prac2 = _create_practitioner(client, npi="2222222222")
    client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], prac1["id"]),
    )
    client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], prac2["id"]),
    )
    resp = client.get(APPOINTMENTS_URL + "/", params={"practitioner_id": prac2["id"]})
    results = resp.json()
    assert len(results) == 1
    assert results[0]["practitioner_id"] == prac2["id"]


def test_filter_by_status(client):
    patient = _create_patient(client)
    prac = _create_practitioner(client)
    appt = client.post(
        APPOINTMENTS_URL + "/",
        json=_make_appointment(patient["id"], prac["id"]),
    ).json()
    client.patch(f"{APPOINTMENTS_URL}/{appt['id']}", json={"status": "completed"})

    resp = client.get(APPOINTMENTS_URL + "/", params={"status": "completed"})
    assert len(resp.json()) == 1

    resp = client.get(APPOINTMENTS_URL + "/", params={"status": "scheduled"})
    assert len(resp.json()) == 0
