from app.agents.planner import PlanningAgent
from app.agents.requirements import RequirementsAgent
from app.models.schemas import PlanRequest


def test_universal_requirements_fallback_exposes_domain_and_risks(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.agents.requirements.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: None,
    )
    result = RequirementsAgent().analyze(
        PlanRequest(goal="Lập kế hoạch mở một lớp học trực tuyến")
    )
    assert result.objective
    assert result.detected_domain == "Cần AI nhận diện từ mô tả"
    assert result.open_questions
    assert result.risks
    assert result.acceptance_criteria


def test_planner_uses_validated_ai_plan(monkeypatch) -> None:
    generated = {
        "goal": "Thiết kế khóa học trực tuyến",
        "industry": "Giáo dục",
        "summary": "Kế hoạch khóa học",
        "steps": [
            {
                "order": 1,
                "title": "Thiết kế nội dung",
                "description": "Xác định mục tiêu học tập và bài học.",
                "requires_approval": False,
            }
        ],
        "safety_notes": ["Không công khai khi chưa được duyệt."],
    }
    monkeypatch.setattr(
        "app.agents.planner.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: generated,
    )
    plan = PlanningAgent().create_plan(
        PlanRequest(goal="Thiết kế khóa học trực tuyến")
    )
    assert plan.summary == "Kế hoạch khóa học"
    assert plan.steps[0].title == "Thiết kế nội dung"


def test_planner_fallback_requires_approval_for_external_actions(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.agents.planner.LLMClient.generate_json",
        lambda self, system_prompt, user_prompt: None,
    )
    plan = PlanningAgent().create_plan(
        PlanRequest(goal="Tạo công cụ tự động đăng bài công khai lên mạng xã hội")
    )
    assert any(step.requires_approval for step in plan.steps)
    assert len(plan.steps) >= 6
