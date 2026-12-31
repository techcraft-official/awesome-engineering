# TechCraft chọn và kiểm tra tài liệu như thế nào?

[English](REVIEW.en.md) · [Vào danh bạ](https://techcraft-official.github.io/awesome-engineering/vi/?utm_source=github)

TechCraft biên soạn các bài tập về Backend, Database và System Design. Tác giả repo gốc sở hữu dự án của họ. TechCraft chọn điểm đọc, đặt tình huống và viết phần giải thích riêng. Liên kết tới dự án không hàm ý tác giả dự án bảo trợ TechCraft.

## Từ repo đến bài tập

1. Chọn tài liệu có thể giải thích một quyết định kỹ thuật. Số Star chỉ cung cấp bối cảnh về repo gốc.
2. Xác định file, chương hoặc ví dụ cụ thể. Giữ riêng nút mở repo và nút đọc tài liệu.
3. Nêu giả định, cách thử và điều kiện khiến giải pháp thất bại. Các Playground là mô phỏng đơn giản. Hãy đo lại trước khi áp dụng.
4. Kiểm tra đường dẫn và nội dung đích. Sửa hoặc thay tài liệu khi đường dẫn hỏng, hướng dẫn lỗi thời hay ví dụ không còn tái hiện được.

## Ví dụ về kiểm tra

Trong bài [khôi phục dữ liệu](https://techcraft-official.github.io/awesome-engineering/repo/build-your-own-x/vi/?utm_source=github), ta cần phân biệt bản ghi thay đổi với giao dịch đã commit. Đối chiếu với [WAL và checkpoint](https://github.com/techcraft-official/database-internals/blob/main/03-wal-and-checkpoints/README.md). Cả bài WAL và bài Isolation đều có thể trả HTTP 200, nên cần so tiêu đề và ID bài.

## Mẫu miễn phí

- [Kiểm tra trước khi đưa dịch vụ lên production](https://github.com/techcraft-official/backend-engineering-roadmap/blob/main/templates/production-readiness.md)
- [Kiểm tra khi thay đổi schema](https://github.com/techcraft-official/database-internals/blob/main/templates/database-migration.md)
- [Kiểm thử sự cố thanh toán](https://github.com/techcraft-official/distributed-systems-patterns/blob/main/templates/payment-failures.md)
- [Phiếu review API](https://github.com/techcraft-official/engineering-cheatsheets/blob/main/templates/api-review.md)
- [Kiểm thử giao diện mobile trước khi chia sẻ](https://github.com/techcraft-official/engineering-cheatsheets/blob/main/cheatsheets/mobile-ui.md)
- [Phiếu tự chấm phỏng vấn thiết kế hệ thống](https://github.com/techcraft-official/system-design-visualized/blob/main/templates/interview-scorecard.md)
- [Mẫu tổng kết sự cố](https://github.com/techcraft-official/production-incident-handbook/blob/main/templates/blameless-postmortem-1page.md)

## Cập nhật và góp ý

Ngày kiểm tra nguồn được ghi ở từng bài. Xem [lịch sử cập nhật](https://github.com/techcraft-official/awesome-engineering/commits/main/). Khi [gửi góp ý](CONTRIBUTING.md), hãy kèm URL bài, bước tái hiện và tài liệu đối chiếu đã bỏ dữ liệu riêng tư.

Danh bạ và các mẫu trên dùng miễn phí. TechCraft có nội dung hội viên trên Patreon và khóa học trên Udemy. Quyền đọc và giá hiện hành được hiển thị tại nền tảng đích.
