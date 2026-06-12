from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_validation_error_returns_structured_response() -> None:
    response = client.post(
        "/api/v1/patients/",
        json={"first_name": "Alice"},  # missing required fields
    )
    assert response.status_code == 422
    data = response.json()
    assert "errors" in data
    assert isinstance(data["errors"], list)
    assert len(data["errors"]) >= 1
    for err in data["errors"]:
        assert err["code"] == "VALIDATION_ERROR"
        assert "message" in err
        assert "field" in err


def test_unhandled_exception_returns_500() -> None:
    @app.get("/api/_test/raise-unhandled")
    def _raise_unhandled() -> None:
        raise RuntimeError("boom")

    response = client.get("/api/_test/raise-unhandled")
    assert response.status_code == 500
    data = response.json()
    assert data == {
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred",
        }
    }


def test_sqlalchemy_error_returns_503() -> None:
    @app.get("/api/_test/raise-db-error")
    def _raise_db_error() -> None:
        raise SQLAlchemyError("connection lost")

    response = client.get("/api/_test/raise-db-error")
    assert response.status_code == 503
    data = response.json()
    assert data == {
        "error": {
            "code": "DATABASE_ERROR",
            "message": "A database error occurred",
        }
    }


def test_integrity_error_returns_409() -> None:
    @app.get("/api/_test/raise-integrity-error")
    def _raise_integrity_error() -> None:
        raise IntegrityError(
            statement="INSERT ...",
            params={},
            orig=Exception("duplicate key"),
        )

    response = client.get("/api/_test/raise-integrity-error")
    assert response.status_code == 409
    data = response.json()
    assert data == {
        "error": {
            "code": "CONFLICT",
            "message": "A data integrity conflict occurred",
        }
    }


def test_error_response_does_not_leak_stack_trace() -> None:
    @app.get("/api/_test/raise-with-detail")
    def _raise_with_detail() -> None:
        raise ValueError("secret internal info should not leak")

    response = client.get("/api/_test/raise-with-detail")
    assert response.status_code == 500
    body = response.text
    assert "secret internal info" not in body
    assert "Traceback" not in body


def test_health_check_still_passes() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
