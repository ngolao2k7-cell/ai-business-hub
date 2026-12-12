# Vận hành liên tục

## Các tiến trình

- API: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Worker supervisor: `python -m app.supervisor`
- Worker đơn lượt để chẩn đoán: `python -m app.worker --once`

API và supervisor là hai tiến trình riêng. Supervisor tự khởi động lại worker khi worker thoát; systemd/Windows Service/managed process platform phải giám sát supervisor và API để khởi động lại sau reboot hoặc crash của máy chủ.

## Linux systemd

Sao chép các unit trong `deploy/systemd/` vào `/etc/systemd/system/`, chỉnh `WorkingDirectory`, `User`, `EnvironmentFile` và đường dẫn Python theo máy chủ, sau đó chạy:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now ai-factory-api.service ai-factory-worker.service
sudo systemctl status ai-factory-api.service ai-factory-worker.service
journalctl -u ai-factory-worker.service -f
```

Không chạy API trực tiếp trên internet nếu chưa cấu hình reverse proxy HTTPS, firewall, xác thực và giới hạn truy cập. Dùng ổ đĩa bền vững cho `data/projects.db`; sao lưu SQLite định kỳ.

## Windows

Cài đặt theo tài khoản Windows hiện tại, không yêu cầu quyền Administrator:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\setup.ps1
```

Script yêu cầu Python 3.11+, tạo `.venv`, cài dependencies, tạo `.env` mặc định, rồi đăng ký hai Scheduled Tasks chạy khi người dùng đăng nhập. Các tác vụ chạy bằng quyền người dùng hiện tại (không phải LocalSystem), để đọc được thư mục dự án và file cấu hình cá nhân. Script kiểm tra endpoint health sau khi khởi động.

Gỡ tác vụ bằng `deploy/windows/uninstall.ps1`. Máy phải bật, không Sleep và tài khoản Windows phải đăng nhập. Sau khi khởi động lại máy, các tác vụ chạy khi đăng nhập. Đây là chế độ chạy nền trên máy cá nhân, không phải máy chủ cloud và không hoạt động khi máy tắt.

API chỉ bind `127.0.0.1`; không mở cổng ra Internet nếu chưa có HTTPS, xác thực và firewall. Không đưa khóa API vào Git.

## Trạng thái và kiểm soát job

- `POST /api/v1/jobs`: tạo job; gửi `idempotency_key` để tránh tạo trùng khi client retry.
- `GET /api/v1/jobs` và `GET /api/v1/jobs/{id}`: theo dõi trạng thái.
- `POST /api/v1/jobs/{id}/pause`, `resume`, `cancel`: điều khiển job chưa kết thúc.
- Worker gia hạn lease định kỳ trong lúc handler chạy; hết lease sẽ được thu hồi ở lượt claim tiếp theo.
- Handler phải idempotent, có timeout hợp lý và chỉ thực hiện hành động ngoài hệ thống khi đã có quyền phù hợp. Hủy job đang chạy không thể đảo ngược tác dụng phụ đã phát sinh; handler cần hỗ trợ hủy hợp tác nếu có tác vụ dài.

## Giới hạn triển khai

Các unit này là cấu hình mẫu, chưa được cài trên máy chủ thật. Muốn chạy 24/7 cần máy chủ luôn bật, secrets được cấu hình, database persistent, HTTPS/authentication, giám sát và backup. Redis chưa bắt buộc; SQLite phù hợp cho một máy/worker, còn triển khai nhiều máy sẽ cần adapter Redis Streams hoặc broker tương đương.
