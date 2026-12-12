# Lộ trình phát triển

## Giai đoạn 1 — Nền móng
- [x] API FastAPI và health check
- [x] Quản lý dự án và SQLite
- [x] Bộ lập kế hoạch và phân tích yêu cầu
- [x] Blueprint tổng thể đa ngành
- [x] CI chạy lint và test
- [x] Hàng đợi công việc SQLite bền vững
- [x] Worker tiến trình riêng, lease, retry giới hạn và handler allowlist
- [x] API enqueue và theo dõi công việc

## Giai đoạn 2 — Runtime tin cậy
- [ ] Supervisor quản lý worker, tự khởi động lại và health monitoring
- [ ] Heartbeat định kỳ trong tác vụ dài
- [ ] Dead-letter queue, pause/resume/cancel và idempotency key
- [ ] Redis Streams adapter tùy chọn cho triển khai nhiều worker
- [ ] Triển khai máy chủ 24/7 và giám sát vận hành

## Giai đoạn 3 — AI đa tác nhân
- [ ] Bộ định tuyến mô hình theo chất lượng, độ trễ và chi phí
- [ ] AI Manager phân công và thay thế agent bị lỗi/treo
- [ ] Lưu ngữ cảnh và bàn giao công việc giữa agent
- [ ] Coding Agent trong workspace cô lập
- [ ] QA/Debug Agent với kiểm thử và rollback

## Giai đoạn 4 — Business & Income Engine
- [ ] Nghiên cứu thị trường và cơ hội kinh doanh có dẫn chứng
- [ ] Mô hình hóa vốn, chi phí, doanh thu và lợi nhuận
- [ ] Tạo sản phẩm số, nội dung và quy trình bán hàng
- [ ] Tích hợp CRM, affiliate và kênh marketing theo quyền được cấp
- [ ] Đo lường hiệu quả thực tế; không cam kết lợi nhuận

## Nguyên tắc phát hành và an toàn

Không tự động thanh toán, giao dịch tài chính, xóa dữ liệu, công khai mã nguồn, triển khai production, đăng bài hoặc gửi tin nhắn khi chưa có quyền và xác nhận phù hợp.
