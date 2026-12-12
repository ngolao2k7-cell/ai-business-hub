from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_project_and_list_projects() -> None:
    response = client.post(
        "/api/v1/projects",
        json={"name": "Ứng dụng quản lý", "industry": "business"},
    )
    assert response.status_code == 200
    project = response.json()
    assert project["name"] == "Ứng dụng quản lý"

    listed = client.get("/api/v1/projects")
    assert listed.status_code == 200
    assert any(item["id"] == project["id"] for item in listed.json())


def test_plan_request_includes_constraints() -> None:
    response = client.post(
        "/api/v1/plans",
        json={
            "goal": "Tạo ứng dụng quản lý lịch hẹn",
            "industry": "retail",
            "constraints": ["Chạy trên Windows", "Giao diện tiếng Việt"],
        },
    )
    assert response.status_code == 200
    plan = response.json()
    assert len(plan["steps"]) >= 6
    assert any("Chạy trên Windows" in step["description"] for step in plan["steps"])


def test_requirements_analysis_endpoint() -> None:
    response = client.post(
        "/api/v1/requirements/analyze",
        json={"goal": "Tạo ứng dụng quản lý lịch hẹn", "industry": "retail"},
    )
    assert response.status_code == 200
    assert response.json()["acceptance_criteria"]


def test_homepage_serves_vietnamese_interface() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Software Factory" in response.text
    assert "Mô tả điều bạn muốn thực hiện" in response.text

def test_factory_blueprint_combines_analysis_and_plan(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.agents.requirements.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: None,
    )
    monkeypatch.setattr(
        "app.agents.planner.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: None,
    )
    response = client.post(
        "/api/v1/factory/blueprint",
        json={"goal": "Thiết kế một khóa học trực tuyến"},
    )
    assert response.status_code == 200
    blueprint = response.json()
    assert blueprint["objective"] == "Thiết kế một khóa học trực tuyến"
    assert blueprint["steps"]
    assert blueprint["acceptance_criteria"]
    assert blueprint["plan_summary"]


def test_background_jobs_can_be_enqueued_and_read() -> None:
    created = client.post(
        "/api/v1/jobs",
        json={
            "task_type": "factory.blueprint",
            "payload": {"goal": "Thiết kế hệ thống quản lý bán hàng"},
            "max_attempts": 2,
        },
    )
    assert created.status_code == 200
    job = created.json()
    assert job["status"] == "queued"
    assert job["attempts"] == 0

    fetched = client.get(f"/api/v1/jobs/{job['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == job["id"]


def test_job_api_supports_idempotency_and_pause_resume_cancel() -> None:
    payload = {
        "task_type": "factory.blueprint",
        "payload": {"goal": "Tạo phần mềm quản lý kho hàng"},
        "idempotency_key": "api-test-job-unique",
    }
    first = client.post("/api/v1/jobs", json=payload)
    second = client.post("/api/v1/jobs", json=payload)
    assert first.status_code == second.status_code == 200
    job_id = first.json()["id"]
    assert second.json()["id"] == job_id

    paused = client.post(f"/api/v1/jobs/{job_id}/pause")
    assert paused.status_code == 200
    assert paused.json()["status"] == "paused"

    resumed = client.post(f"/api/v1/jobs/{job_id}/resume")
    assert resumed.status_code == 200
    assert resumed.json()["status"] == "queued"

    cancelled = client.post(f"/api/v1/jobs/{job_id}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


def test_runtime_status_endpoint_returns_queue_and_workers() -> None:
    response = client.get("/api/v1/runtime/status")
    assert response.status_code == 200
    body = response.json()
    assert "queue" in body
    assert "workers" in body
    assert "queued" in body["queue"]
