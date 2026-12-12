# AI Software Factory

Nền tảng trợ lý xây dựng phần mềm đa ngành, giao tiếp tiếng Việt: phân tích yêu cầu, lập kế hoạch, phát triển, kiểm thử và chuẩn bị đóng gói.

## V1 hiện tại
- API FastAPI và tài liệu OpenAPI.
- Quản lý dự án trong bộ nhớ (bản thử nghiệm).
- Agent phân tích yêu cầu và lập kế hoạch cơ bản.
- Kiểm thử tự động và GitHub Actions CI.

## Chạy trên Windows
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```
Mở http://127.0.0.1:8000/docs. Chạy test bằng `pytest`.

## Cấu hình
Sao chép `.env.example` thành `.env`. Không commit API key, token hoặc mật khẩu.

## Nguyên tắc an toàn
Mọi thao tác xóa dữ liệu, thanh toán, công khai mã nguồn hoặc triển khai production phải có phê duyệt rõ ràng. Mã do AI tạo cần chạy trong workspace cô lập và qua kiểm thử.
