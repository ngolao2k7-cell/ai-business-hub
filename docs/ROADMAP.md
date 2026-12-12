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
- [x] Supervisor quản lý worker, tự khởi động lại với exponential backoff
- [x] Heartbeat định kỳ cho worker và tác vụ dài
- [x] Pause/resume/cancel và idempotency key cho job
- [ ] Dead-letter queue riêng, chính sách retry/backoff có cấu hình và công cụ replay
- [ ] Redis Streams adapter tùy chọn cho triển khai nhiều worker
- [ ] Triển khai máy chủ 24/7, giám sát API/supervisor và cảnh báo vận hành

## Giai đoạn 3 — AI đa tác nhân
- [ ] Bộ định tuyến mô hình theo chất lượng, độ trễ và chi phí
- [ ] AI Manager phân công và thay thế agent bị lỗi/treo
- [ ] Lưu ngữ cảnh và bàn giao công việc giữa agent
- [ ] Coding Agent trong workspace cô lập
- [ ] QA/Debug Agent với kiểm thử và rollback
- [ ] Release Agent đóng gói, phát hành và tạo ghi chú phát hành có phê duyệt

## Giai đoạn 4 — Business & Income Engine
- [ ] Nghiên cứu thị trường và cơ hội kinh doanh có dẫn chứng
- [ ] Mô hình hóa vốn, chi phí, doanh thu và lợi nhuận
- [ ] Tạo sản phẩm số, nội dung và quy trình bán hàng
- [ ] Tích hợp CRM, affiliate và kênh marketing theo quyền được cấp
- [ ] Đo lường hiệu quả thực tế; không cam kết lợi nhuận

## Việc ưu tiên tiếp theo
1. Hoàn thiện kiểm thử và quản lý vòng đời worker/supervisor trên Windows.
2. Bổ sung dead-letter queue và cơ chế retry có backoff.
3. Xây dựng agent orchestration có trạng thái, nhật ký và khả năng resume.
4. Thiết kế sandbox cho Coding Agent trước khi cho phép chạy mã được tạo.
5. Hoàn thiện bộ cài Windows và quy trình cập nhật an toàn.

## Nguyên tắc phát hành và an toàn

Không tự động thanh toán, giao dịch tài chính, xóa dữ liệu, công khai mã nguồn, triển khai production, đăng bài hoặc gửi tin nhắn khi chưa có quyền và xác nhận phù hợp.
