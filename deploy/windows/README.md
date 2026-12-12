# Cài đặt AI Software Factory trên Windows

Tài liệu này dành cho Windows 10/11. Bộ cài chạy bằng tài khoản Windows hiện tại, không yêu cầu quyền Administrator.

## Trước khi bắt đầu

- Python 3.11 trở lên, có Python Launcher (`py`).
- Kết nối Internet trong lần cài đầu để tải thư viện.
- Giải nén ZIP của nhánh `ai-software-factory-v1` vào thư mục người dùng có quyền ghi.

## Cài đặt

1. Mở thư mục gốc dự án (thư mục có `pyproject.toml`).
2. Nhấp vào thanh địa chỉ File Explorer, nhập `powershell`, nhấn Enter.
3. Chạy lệnh:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\setup.ps1
   ```

4. Chỉ coi là cài đặt thành công khi script xác nhận **cả API healthy và worker heartbeat healthy**.

Nếu báo không tìm thấy Python Launcher hoặc thiếu Python 3.11, cài Python 3.11+ từ https://www.python.org/downloads/windows/ rồi chạy lại. Khi cài Python, bật tùy chọn cài Python Launcher và Add Python to PATH.

## Mở và kiểm tra

- Giao diện: http://127.0.0.1:8000/
- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/api/v1/health
- Worker/runtime: http://127.0.0.1:8000/api/v1/runtime/status

Có thể kiểm tra hai tác vụ trong Windows Task Scheduler: **AI Software Factory API** và **AI Software Factory Worker**.

### Điều khiển API và Worker

Từ thư mục gốc dự án, dùng script chỉ tác động tới đúng hai Scheduled Tasks của ứng dụng:

```powershell
# Xem trạng thái tác vụ và kết quả chạy gần nhất
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\control.ps1 -Action Status

# Yêu cầu khởi động cả API và Worker
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\control.ps1 -Action Start

# Yêu cầu dừng cả hai
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\control.ps1 -Action Stop

# Khởi động lại cả hai
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\control.ps1 -Action Restart
```

Các lệnh Start/Stop/Restart là yêu cầu gửi tới Windows Task Scheduler; chúng không tự chứng minh API hoặc worker đã healthy. Sau khi Start/Restart, kiểm tra lại hai endpoint health và runtime ở trên. Script không nhận tên task tùy ý, không xóa task và không xóa dữ liệu.

## Giới hạn vận hành

- Hai tác vụ khởi động khi tài khoản Windows cài đặt đăng nhập; máy phải bật và không ở chế độ Sleep.
- API chỉ bind vào `127.0.0.1`, không mở trực tiếp ra Internet.
- Bộ cài chờ tối đa 30 giây để xác nhận API health và ít nhất một worker có `online=true` trong runtime status. Nếu một trong hai không sẵn sàng, script dừng với thông báo trạng thái Scheduled Task; không báo cài đặt thành công.
- Mặc định không cấu hình API AI trả phí. Phân tích sẽ dùng logic dự phòng nếu chưa cấu hình nhà cung cấp.
- Đây là bộ cài PowerShell, chưa phải ứng dụng EXE. Việc script kiểm tra thành công trên một máy không thay thế heartbeat thực tế trên máy khác.

## Gỡ cài đặt

Mở PowerShell tại thư mục gốc dự án và chạy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\uninstall.ps1
```

Script gỡ các Scheduled Tasks của ứng dụng. Thư mục dự án, môi trường `.venv`, dữ liệu SQLite và log được giữ nguyên; tự sao lưu nếu muốn di chuyển hoặc xóa chúng.
