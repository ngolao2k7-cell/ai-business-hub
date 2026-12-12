# Kiến trúc

Nguyên tắc: tiếng Việt mặc định; tách API, điều phối và agent; thay nhà cung cấp mô hình không ảnh hưởng nghiệp vụ; kiểm thử tự động; giới hạn quyền và cô lập môi trường chạy mã.

Agent dự kiến:
1. Requirement Agent — phân tích yêu cầu và tiêu chí nghiệm thu.
2. Architect Agent — kiến trúc và dữ liệu.
3. Coding Agent — tạo/sửa mã trong workspace.
4. QA Agent — kiểm thử.
5. Debug Agent — phân tích lỗi và đề xuất sửa.
6. Release Agent — đóng gói và ghi chú phát hành.

Luồng: yêu cầu -> phân tích -> kế hoạch -> phê duyệt -> tạo mã -> kiểm thử -> rà soát -> bàn giao.

Giới hạn bản đầu: lưu dự án trong bộ nhớ, lập kế hoạch theo quy tắc; chưa có LLM, đăng nhập, database bền vững, UI hoặc thực thi mã.
