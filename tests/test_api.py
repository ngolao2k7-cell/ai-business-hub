from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_project() -> None:
    response = client.post("/api/v1/projects", json={"name": "Ứng dụng quản lý", "industry": "business"})
    assert response.status_code == 200
    assert response.json()["name"] == "Ứng dụng quản lý"


def test_plan_request() -> None:
    response = client.post("/api/v1/plans", json={"goal": "Tạo ứng dụng quản lý lịch hẹn", "industry": "retail"})
    assert response.status_code == 200
    assert len(response.json()["steps"]) >= 5
