import json

from pydantic import BaseModel, Field, ValidationError

from app.core.llm import LLMClient
from app.models.schemas import PlanRequest


class RequirementAnalysis(BaseModel):
    objective: str
    detected_domain: str = "Chưa xác định"
    target_users: list[str] = Field(default_factory=list)
    core_features: list[str] = Field(default_factory=list)
    workflows: list[str] = Field(default_factory=list)
    data_entities: list[str] = Field(default_factory=list)
    recommended_platforms: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)


class RequirementsAgent:
    """AI-backed, domain-agnostic analyst with a deterministic offline fallback."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def analyze(self, request: PlanRequest) -> RequirementAnalysis:
        prompt = {
            "goal": request.goal,
            "industry": request.industry,
            "constraints": request.constraints,
        }
        generated = self.llm.generate_json(
            "Bạn là chuyên gia phân tích yêu cầu đa ngành. Hiểu yêu cầu tự nhiên thuộc bất kỳ "
            "lĩnh vực nào: kinh doanh, sáng tạo, vận hành, giáo dục, nghiên cứu, kỹ thuật hoặc "
            "phần mềm. Tự nhận diện lĩnh vực; không ép yêu cầu thành ứng dụng nếu không phù hợp. "
            "Trả JSON hợp lệ bằng tiếng Việt với các trường: objective, detected_domain, "
            "target_users, core_features, workflows, data_entities, recommended_platforms, "
            "assumptions, open_questions, risks, acceptance_criteria. Dùng mảng cho các trường "
            "danh sách. Không bịa dữ kiện; nêu giả định và câu hỏi còn thiếu rõ ràng.",
            json.dumps(prompt, ensure_ascii=False),
        )
        if generated:
            try:
                return RequirementAnalysis.model_validate(generated)
            except ValidationError:
                pass

        return RequirementAnalysis(
            objective=request.goal.strip(),
            detected_domain=request.industry if request.industry != "general" else "Cần AI nhận diện từ mô tả",
            assumptions=[
                "Ưu tiên phương án đơn giản, có thể kiểm chứng trước khi mở rộng.",
                *request.constraints,
            ],
            open_questions=[
                "Kết quả cuối cùng bạn muốn nhận được là gì?",
                "Ai sẽ trực tiếp sử dụng hoặc hưởng lợi từ kết quả này?",
                "Có giới hạn về nền tảng, thời gian, ngân sách hoặc công cụ không?",
            ],
            risks=[
                "Yêu cầu có thể còn thiếu dữ liệu hoặc tiêu chí đo lường.",
                "Các hành động ảnh hưởng đến tài khoản, dữ liệu hoặc bên thứ ba cần được duyệt.",
            ],
            recommended_platforms=["Sẽ xác định sau khi làm rõ đầu ra và môi trường sử dụng"],
            acceptance_criteria=[
                "Đầu ra đáp ứng đúng mục tiêu được mô tả.",
                "Các giả định và giới hạn được ghi rõ.",
                "Có cách kiểm tra chất lượng trước khi bàn giao.",
            ],
        )
