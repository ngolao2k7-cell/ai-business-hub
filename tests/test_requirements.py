from app.agents.requirements import RequirementsAgent
from app.models.schemas import PlanRequest


def test_requirements_agent_returns_acceptance_criteria() -> None:
    result = RequirementsAgent().analyze(
        PlanRequest(goal="Tạo ứng dụng đặt lịch cho cửa hàng", industry="retail")
    )
    assert result.objective.startswith("Tạo ứng dụng")
    assert result.acceptance_criteria
    assert result.open_questions
