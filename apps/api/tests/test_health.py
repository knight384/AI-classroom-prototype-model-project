import pytest
from fastapi.testclient import TestClient
from pydantic import AnyHttpUrl

from classroom.config import Settings
from classroom.http.main import create_app


@pytest.fixture
def app():
    return create_app(Settings(_env_file=None, cors_origins=[AnyHttpUrl("http://localhost:3000")]))


@pytest.mark.parametrize("path", ["/health", "/api/v1/health"])
def test_health(app, path):
    response = TestClient(app).get(path)
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "classroom-api"}
    assert response.headers["x-request-id"]
    assert response.headers["cache-control"] == "no-store"


def test_error_has_no_input(app):
    response = TestClient(app).get("/private-value")
    assert response.status_code == 404
    assert response.json()["request_id"] == response.headers["x-request-id"]
    assert "private-value" not in response.text


def test_unhandled_error_is_redacted(app):
    @app.get("/failing")
    def failing():
        raise RuntimeError("sensitive-value")

    response = TestClient(app).get("/failing", headers={"Origin": "http://localhost:3000"})
    assert response.status_code == 500
    assert response.json()["code"] == "internal_error"
    assert "sensitive-value" not in response.text
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_cors(app):
    client = TestClient(app)
    allowed = client.get("/health", headers={"Origin": "http://localhost:3000"})
    denied = client.get("/health", headers={"Origin": "https://other.example"})
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "access-control-allow-origin" not in denied.headers
