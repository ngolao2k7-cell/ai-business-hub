# Kiến trúc

Nguyên tắc: tiếng Việt mặc định; tách API, điều phối và agent; thay nhà cung cấp mô hình không ảnh hưởng nghiệp vụ; kiểm thử tự động; giới hạn quyền và cô lập môi trường chạy mã.

## Runtime và hàng đợi công việc

- SQLite là nguồn dữ liệu bền vững cho dự án và công việc trong chế độ đơn máy.
- `JobStore` lưu trạng thái queued/running/completed/failed, số lần thử, kết quả, lỗi và lease.
- Worker chạy thành tiến trình riêng bằng `python -m app.worker`; API không tự giả vờ rằng worker đang chạy.
- Worker chỉ thực thi handler được đăng ký rõ ràng; payload không bao giờ được coi là mã lệnh.
- Lease hết hạn cho phép worker khác nhận lại công việc; số lần thử có giới hạn.
- `factory.blueprint` là handler nền đầu tiên. Các handler khác phải được đăng ký có kiểm thử.
- Redis Streams là adapter mở rộng cho nhiều máy/worker trong tương lai; plugin Redis không đồng nghĩa đã có Redis server hoặc thông tin kết nối.

## Agent dự kiến

1. Requirement Agent — phân tích yêu cầu và tiêu chí nghiệm thu.
2. Architect Agent — kiến trúc và dữ liệu.
3. Coding Agent — tạo/sửa mã trong workspace cô lập.
4. QA Agent — kiểm thử.
5. Debug Agent — phân tích lỗi và đề xuất sửa.
6. Release Agent — đóng gói và ghi chú phát hành.
7. Business & Income Agent — nghiên cứu cơ hội kinh doanh, kiểm tra chi phí, doanh thu và rủi ro.

Luồng: yêu cầu -> phân tích -> hàng đợi -> phân công -> thực thi -> kiểm thử -> rà soát -> bàn giao.

## Giới hạn hiện tại

Đã có API, SQLite project store, phân tích/lập kế hoạch, blueprint, hàng đợi SQLite và worker tiến trình riêng. Chưa có supervisor triển khai 24/7, tự sinh/sửa mã an toàn, sandbox thực thi mã, Redis server được cấu hình, tích hợp mạng xã hội/bán hàng, hay hệ thống tạo thu nhập đã được xác minh.

Các hành động công khai, thanh toán, giao dịch tài chính, xóa dữ liệu hoặc gửi dữ liệu ra ngoài cần phê duyệt rõ ràng.
