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

Có script mẫu tại `deploy/windows/install.ps1` và `deploy/windows/uninstall.ps1`. Tạo `.venv`, cài dependencies và cấu hình `.env` trước; sau đó mở PowerShell bằng quyền Administrator và chạy `deploy/windows/install.ps1`. Script đăng ký hai Scheduled Tasks chạy lúc khởi động máy và tự thử khởi động lại khi lỗi, dưới tài khoản LocalSystem. Kiểm tra quyền đọc/ghi thư mục dự án và `.env` trước khi dùng; API chỉ bind `127.0.0.1`. Gỡ bằng `deploy/windows/uninstall.ps1`. Giữ cửa sổ terminal không phải cách triển khai 24/7 đáng tin cậy.

## Trạng thái và kiểm soát job

- `POST /api/v1/jobs`: tạo job; gửi `idempotency_key` để tránh tạo trùng khi client retry.
- `GET /api/v1/jobs` và `GET /api/v1/jobs/{id}`: theo dõi trạng thái.
- `POST /api/v1/jobs/{id}/pause`, `resume`, `cancel`: điều khiển job chưa kết thúc.
- Worker gia hạn lease định kỳ trong lúc handler chạy; hết lease sẽ được thu hồi ở lượt claim tiếp theo.
- Handler phải idempotent, có timeout hợp lý và chỉ thực hiện hành động ngoài hệ thống khi đã có quyền phù hợp. Hủy job đang chạy không thể đảo ngược tác dụng phụ đã phát sinh; handler cần hỗ trợ hủy hợp tác nếu có tác vụ dài.

## Giới hạn triển khai

Các unit này là cấu hình mẫu, chưa được cài trên máy chủ thật. Muốn chạy 24/7 cần máy chủ luôn bật, secrets được cấu hình, database persistent, HTTPS/authentication, giám sát và backup. Redis chưa bắt buộc; SQLite phù hợp cho một máy/worker, còn triển khai nhiều máy sẽ cần adapter Redis Streams hoặc broker tương đương.
