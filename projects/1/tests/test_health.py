from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version_identifies_project() -> None:
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json()["project"] == "1"
