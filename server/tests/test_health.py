# 13.1: the server answers on one route, so the page can show it is connected
from fastapi.testclient import TestClient

from app.api.main import app


def test_health_answers_ok() -> None:
    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
