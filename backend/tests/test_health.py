from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_health_check_version_matches_settings() -> None:
    response = client.get("/api/health")
    assert response.json()["version"] == settings.app_version


def test_health_check_returns_json() -> None:
    response = client.get("/api/health")
    assert response.headers["content-type"] == "application/json"


def test_unknown_route_returns_404() -> None:
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
