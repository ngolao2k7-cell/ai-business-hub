from app.models.schemas import PlanRequest, PlanStep, WorkPlan


class PlanningAgent:
    """Safe deterministic baseline; replaceable by an LLM-backed agent."""

    def create_plan(self, request: PlanRequest) -> WorkPlan:
        steps = [
            PlanStep(order=1, title="Làm rõ yêu cầu", description="Xác định mục tiêu, người dùng và kết quả bàn giao."),
            PlanStep(order=2, title="Thiết kế giải pháp", description="Chọn kiến trúc, công nghệ và dữ liệu."),
            PlanStep(order=3, title="Xây dựng phiên bản đầu", description="Tạo chức năng cốt lõi theo từng phần nhỏ."),
            PlanStep(order=4, title="Kiểm thử và sửa lỗi", description="Kiểm tra luồng chính, lỗi và trường hợp biên."),
            PlanStep(order=5, title="Bàn giao", description="Viết hướng dẫn và chuẩn bị gói triển khai."),
        ]
        risky = ("thanh toán", "payment", "xóa dữ liệu", "delete", "deploy", "đăng công khai", "production")
        if any(term in request.goal.lower() for term in risky):
            steps.append(PlanStep(order=6, title="Chờ phê duyệt", description="Xác nhận phạm vi trước hành động bên ngoài.", requires_approval=True))
        if request.constraints:
            steps.insert(
                1,
                PlanStep(
                    order=2,
                    title="Kiểm tra ràng buộc",
                    description="Đưa các ràng buộc sau vào thiết kế: " + "; ".join(request.constraints),
                ),
            )
            steps = [step.model_copy(update={"order": index}) for index, step in enumerate(steps, start=1)]
        return WorkPlan(
            goal=request.goal,
            industry=request.industry,
            summary="Kế hoạch nền được tạo an toàn; chưa tự chạy lệnh hay thay đổi hệ thống.",
            steps=steps,
            safety_notes=[
                "Không đưa mật khẩu, token hoặc API key vào yêu cầu hay mã nguồn.",
                "Không tự ý thanh toán, xóa dữ liệu, công khai hoặc triển khai production.",
                "Mã tạo ra sau này phải chạy trong workspace cô lập và qua kiểm thử.",
            ],
        )
