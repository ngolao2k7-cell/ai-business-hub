from app.agents.requirements import RequirementsAgent
from app.models.schemas import PlanRequest


def test_requirements_agent_uses_ai_result_when_available(monkeypatch) -> None:
    expected = {
        "objective": "Tạo ứng dụng bán hàng",
        "target_users": ["Chủ cửa hàng"],
        "core_features": ["Quản lý sản phẩm", "Tạo đơn hàng"],
        "assumptions": [],
        "open_questions": [],
        "acceptance_criteria": ["Tạo được đơn hàng"],
    }
    monkeypatch.setattr(
        "app.agents.requirements.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: expected,
    )

    result = RequirementsAgent().analyze(
        PlanRequest(goal="Tạo ứng dụng bán hàng", industry="retail")
    )

    assert result.objective == expected["objective"]
    assert result.core_features == expected["core_features"]


def test_requirements_agent_falls_back_when_ai_unavailable(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.agents.requirements.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: None,
    )

    result = RequirementsAgent().analyze(
        PlanRequest(
            goal="Tạo ứng dụng quản lý lịch hẹn",
            industry="services",
            constraints=["Chạy trên Windows"],
        )
    )

    assert result.objective == "Tạo ứng dụng quản lý lịch hẹn"
    assert "Chạy trên Windows" in result.assumptions
    assert result.acceptance_criteria
