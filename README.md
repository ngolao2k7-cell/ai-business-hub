# AI Software Factory

Nền tảng trợ lý xây dựng phần mềm đa ngành, giao tiếp tiếng Việt: phân tích yêu cầu, lập kế hoạch, quản lý dự án và chuẩn bị quy trình phát triển phần mềm.

## Tính năng nền V1
- API FastAPI và tài liệu OpenAPI tại `/docs`.
- Tạo và liệt kê dự án; dữ liệu được lưu bằng SQLite, không mất khi khởi động lại.
- Agent phân tích yêu cầu và trả về tiêu chí nghiệm thu.
- Agent lập kế hoạch, có xét ràng buộc của người dùng.
- Kiểm thử tự động và GitHub Actions CI.

## Chạy trên Windows
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```
Mở http://127.0.0.1:8000/docs. Chạy kiểm thử bằng `pytest -q`.

## API chính
- `GET /api/v1/health` — kiểm tra dịch vụ.
- `POST /api/v1/projects` — tạo dự án.
- `GET /api/v1/projects` — liệt kê dự án.
- `POST /api/v1/requirements/analyze` — phân tích yêu cầu.
- `POST /api/v1/plans` — tạo kế hoạch.

## Cấu hình
Sao chép `.env.example` thành `.env`. Có thể thay `DATABASE_PATH` để đổi nơi lưu dữ liệu. Không commit API key, token hoặc mật khẩu.

## Giới hạn hiện tại
Bộ phân tích và lập kế hoạch vẫn là logic nền theo quy tắc, chưa kết nối mô hình AI thật. Chưa có giao diện đồ họa, tài khoản người dùng, agent viết mã hoặc gói cài Windows. Đây là các phần sẽ được xây dựng tiếp.

## An toàn
Không tự ý thanh toán, xóa dữ liệu, công khai mã nguồn hoặc triển khai production. Khi bổ sung khả năng chạy mã, phải sử dụng workspace cô lập, giới hạn quyền và kiểm thử trước khi bàn giao.
