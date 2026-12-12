import json

from pydantic import ValidationError

from app.core.llm import LLMClient
from app.models.schemas import PlanRequest, PlanStep, WorkPlan


class PlanningAgent:
    """LLM-backed universal planner with a safe deterministic fallback."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def create_plan(self, request: PlanRequest) -> WorkPlan:
        prompt = {
            "goal": request.goal,
            "industry": request.industry,
            "constraints": request.constraints,
        }
        generated = self.llm.generate_json(
            "Bạn là kiến trúc sư giải pháp đa ngành. Lập kế hoạch thực thi cụ thể cho yêu cầu "
            "bất kỳ, không mặc định đó là phần mềm nếu người dùng không yêu cầu. Trả JSON tiếng Việt "
            "với các trường goal, industry, summary, steps (mảng gồm order, title, description, "
            "requires_approval), safety_notes. Chia nhỏ theo thứ tự, có đầu ra kiểm chứng được. "
            "Đánh dấu requires_approval cho thanh toán, xóa dữ liệu, gửi nội dung ra ngoài, "
            "công khai hoặc triển khai production. Không tự thực hiện các hành động đó.",
            json.dumps(prompt, ensure_ascii=False),
        )
        if generated:
            try:
                plan = WorkPlan.model_validate(generated)
                if plan.steps:
                    return plan
            except ValidationError:
                pass

        steps = [
            PlanStep(order=1, title="Hiểu mục tiêu", description="Xác định kết quả cần đạt, đối tượng sử dụng và phạm vi."),
            PlanStep(order=2, title="Phân tích bối cảnh", description="Nhận diện lĩnh vực, quy trình, dữ liệu và các ràng buộc."),
            PlanStep(order=3, title="Thiết kế giải pháp", description="Đề xuất phương án, công cụ, kiến trúc và tiêu chí nghiệm thu."),
            PlanStep(order=4, title="Xây dựng từng phần", description="Ưu tiên phần cốt lõi, tạo đầu ra nhỏ có thể kiểm tra."),
            PlanStep(order=5, title="Kiểm thử và hoàn thiện", description="Đối chiếu tiêu chí, xử lý lỗi và ghi lại giới hạn."),
            PlanStep(order=6, title="Bàn giao", description="Chuẩn bị sản phẩm, hướng dẫn sử dụng và bước tiếp theo."),
        ]
        if request.constraints:
            steps.insert(
                1,
                PlanStep(
                    order=2,
                    title="Áp dụng ràng buộc",
                    description="Các điều kiện cần tuân thủ: " + "; ".join(request.constraints),
                ),
            )
            steps = [step.model_copy(update={"order": index}) for index, step in enumerate(steps, start=1)]
        risky = ("thanh toán", "payment", "xóa dữ liệu", "delete", "deploy", "đăng công khai", "công khai", "production", "gửi email", "đăng bài")
        safety_notes = [
            "Không đưa mật khẩu, token hoặc API key vào yêu cầu hay mã nguồn.",
            "Không tự ý thanh toán, xóa dữ liệu, gửi nội dung ra ngoài, công khai hoặc triển khai production.",
            "Mọi mã được tạo sau này phải chạy trong workspace cô lập và qua kiểm thử.",
        ]
        if any(term in request.goal.lower() for term in risky):
            steps.append(PlanStep(
                order=len(steps) + 1,
                title="Chờ người dùng phê duyệt",
                description="Xác nhận nội dung và phạm vi trước khi thực hiện hành động có tác động bên ngoài.",
                requires_approval=True,
            ))
        return WorkPlan(
            goal=request.goal,
            industry=request.industry,
            summary="Kế hoạch nền đa ngành; hệ thống chưa tự chạy lệnh hoặc thay đổi hệ thống.",
            steps=steps,
            safety_notes=safety_notes,
        )
