import json

from pydantic import BaseModel, Field, ValidationError

from app.core.llm import LLMClient
from app.models.schemas import PlanRequest


class RequirementAnalysis(BaseModel):
    objective: str
    target_users: list[str] = Field(default_factory=list)
    core_features: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)


class RequirementsAgent:
    """AI-backed requirements analyst with a deterministic offline fallback."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def analyze(self, request: PlanRequest) -> RequirementAnalysis:
        prompt = {
            "goal": request.goal,
            "industry": request.industry,
            "constraints": request.constraints,
        }
        generated = self.llm.generate_json(
            "Bạn là chuyên gia phân tích nghiệp vụ và kiến trúc phần mềm. "
            "Trả lời bằng JSON hợp lệ, tiếng Việt. Không bịa dữ kiện; "
            "nêu giả định rõ ràng. Các trường bắt buộc: objective, target_users, "
            "core_features, assumptions, open_questions, acceptance_criteria.",
            json.dumps(prompt, ensure_ascii=False),
        )
        if generated:
            try:
                return RequirementAnalysis.model_validate(generated)
            except ValidationError:
                pass

        return RequirementAnalysis(
            objective=request.goal.strip(),
            assumptions=[
                f"Lĩnh vực hoạt động: {request.industry}",
                "Ưu tiên phiên bản nhỏ có thể chạy và kiểm thử được trước.",
                *request.constraints,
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
