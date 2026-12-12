from pydantic import BaseModel, Field

from app.models.schemas import PlanRequest


class RequirementAnalysis(BaseModel):
    objective: str
    target_users: list[str] = Field(default_factory=list)
    core_features: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)


class RequirementsAgent:
    """Deterministic starter analysis; later backed by an LLM provider."""

    def analyze(self, request: PlanRequest) -> RequirementAnalysis:
        goal = request.goal.strip()
        return RequirementAnalysis(
            objective=goal,
            assumptions=[
                f"Lĩnh vực hoạt động: {request.industry}",
                "Ưu tiên phiên bản nhỏ có thể chạy và kiểm thử được trước.",
            ],
            open_questions=[
                "Ai là người dùng chính?",
                "Ba chức năng quan trọng nhất cần có là gì?",
                "Ứng dụng chạy trên Windows, web hay cả hai?",
            ],
            acceptance_criteria=[
                "Người dùng hoàn thành được luồng nghiệp vụ cốt lõi.",
                "Dữ liệu đầu vào được kiểm tra hợp lệ.",
                "Có kiểm thử cho chức năng chính và trường hợp lỗi.",
            ],
        )
