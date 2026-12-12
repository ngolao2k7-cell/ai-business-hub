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
- `GET /api/v1/runtime/status` — trạng thái hàng đợi và heartbeat của worker.
- `POST /api/v1/jobs` — xếp một tác vụ vào hàng đợi; hỗ trợ `idempotency_key`.
- `GET /api/v1/jobs` và `GET /api/v1/jobs/{id}` — theo dõi tác vụ.
- `POST /api/v1/jobs/{id}/pause`, `/resume`, `/cancel` — điều khiển vòng đời tác vụ.
- `POST /api/v1/projects` — tạo dự án.
- `GET /api/v1/projects` — liệt kê dự án.
- `POST /api/v1/requirements/analyze` — phân tích yêu cầu.
- `POST /api/v1/plans` — tạo kế hoạch.

## Cấu hình
Sao chép `.env.example` thành `.env`. Có thể thay `DATABASE_PATH` để đổi nơi lưu dữ liệu. Không commit API key, token hoặc mật khẩu.

### Kết nối mô hình AI
Bộ phân tích yêu cầu hỗ trợ API tương thích OpenAI Chat Completions. Điền `LLM_PROVIDER=openai`, `LLM_BASE_URL`, `LLM_API_KEY` và `LLM_MODEL` trong `.env`. Có thể dùng nhà cung cấp tương thích khác bằng cách thay `LLM_BASE_URL`. Nếu chưa cấu hình hoặc dịch vụ AI gặp lỗi, ứng dụng tự quay về chế độ phân tích nền; API key không được hiển thị trong phản hồi.

## Giới hạn hiện tại
Ứng dụng đã có giao diện web nội bộ, API, hàng đợi công việc và worker nền. Bộ phân tích yêu cầu có thể gọi API tương thích OpenAI nếu người dùng tự cấu hình; nếu không, hệ thống dùng logic dự phòng không cần API. Bộ lập kế hoạch hiện vẫn theo quy tắc. Chưa có tài khoản người dùng, Coding Agent an toàn hoàn chỉnh hoặc bộ cài Windows dạng EXE.

## An toàn
Không tự ý thanh toán, xóa dữ liệu, công khai mã nguồn hoặc triển khai production. Khi bổ sung khả năng chạy mã, phải sử dụng workspace cô lập, giới hạn quyền và kiểm thử trước khi bàn giao.


## Phân tích và lập kế hoạch đa ngành

- Để trống lĩnh vực để hệ thống tự nhận diện từ mô tả; không giới hạn ở các ngành có sẵn.
- Bộ phân tích có cấu trúc cho mục tiêu, người dùng, chức năng/đầu việc, quy trình, dữ liệu, nền tảng, giả định, câu hỏi, rủi ro và tiêu chí nghiệm thu.
- Bộ lập kế hoạch có thể dùng LLM tương thích OpenAI nếu được cấu hình; khi không có API hoặc nhà cung cấp gặp lỗi, hệ thống dùng phương án dự phòng an toàn.
- Các hành động có tác động bên ngoài như thanh toán, xóa dữ liệu, gửi nội dung, công khai hoặc triển khai production phải có phê duyệt.


## Chạy bộ máy nền liên tục

API và worker là hai tiến trình riêng. Trong cửa sổ PowerShell thứ nhất, chạy API:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Trong cửa sổ PowerShell thứ hai, chạy supervisor để worker tự khởi động lại khi gặp lỗi:

```powershell
python -m app.supervisor
```

Để triển khai lâu dài, cấu hình hai tiến trình này thành Windows Services hoặc Scheduled Tasks với quyền khởi động cùng hệ thống và restart on failure. Hướng dẫn Linux systemd nằm tại `docs/OPERATIONS.md`.

Worker hiện chỉ thực thi các handler đã đăng ký, chưa phải AI tự viết và chạy mã tùy ý. Chưa có máy chủ production được triển khai tự động; muốn hoạt động 24/7 cần cài dịch vụ trên máy chủ luôn bật, cấu hình HTTPS, xác thực, secrets, ổ đĩa bền vững, backup và giám sát.


## Cài đặt nhanh trên Windows

Yêu cầu Python 3.11+ và kết nối Internet trong lần cài đầu để tải các thư viện Python. Không cần quyền Administrator và không cần bật dịch vụ AI trả phí.

1. Tải ZIP của nhánh `ai-software-factory-v1` từ GitHub và giải nén vào thư mục bạn có quyền ghi.
2. Mở PowerShell tại thư mục vừa giải nén.
3. Chạy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\setup.ps1
```

Script tạo môi trường Python, cài ứng dụng, tạo `.env` mặc định không dùng API trả phí và đăng ký API/worker chạy khi tài khoản Windows hiện tại đăng nhập. Mở giao diện tại http://127.0.0.1:8000/ .

Đây là cài đặt tự động bằng PowerShell, chưa phải file EXE một lần nhấn. Máy phải bật, không Sleep và tài khoản Windows cần đăng nhập để các tác vụ khởi động. Không dùng chế độ này để mở API ra Internet.


## Mở ứng dụng bằng một lần nhấp

Sau khi giải nén mã nguồn, nhấp đúp vào `OPEN_AI_FACTORY.bat`. Nếu chưa cài đặt, tệp sẽ gọi trình cài đặt Windows; nếu đã cài, nó sẽ khởi động các tác vụ API/worker và mở giao diện trong trình duyệt. Lần cài đầu vẫn cần Python 3.11+ và Internet để tải thư viện.

GitHub Actions tạo gói ZIP Windows cho mỗi lần cập nhật nhánh `ai-software-factory-v1`. Tải gói trong mục Actions → workflow “Package Windows source” → Artifacts. Gói ZIP chứa mã nguồn và trình cài đặt; đây chưa phải EXE độc lập.
