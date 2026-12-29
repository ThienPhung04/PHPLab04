# Phần hoàn thành trên source của giảng viên

MiniShop MVC được sao chép từ Source Code Instruction đã cung cấp. ClubHub được phát triển từ Starter TODO đi kèm; core/view và các phần có sẵn được giữ làm nền, không tự nhận viết mới toàn bộ mã tham khảo.

| Nhóm | Phần đã hoàn thành |
|---|---|
| 01 | Đủ 7 route còn thiếu, thứ tự route create, 404/405 và Allow |
| 02a-e | Ngày tương lai, chỗ còn, hết chỗ, đã bắt đầu, capacity không dưới số đăng ký |
| 03a-c | Lọc category/upcoming, attendees JOIN users |
| 04a-e | Sửa/cập nhật/xóa/người tham gia, chặn sửa sự kiện đã qua |
| 05a-d | Vé sớm 80%, nhóm 90%, điều kiện áp dụng; miễn phí chỉ thường |
| 06 | Transaction, FOR UPDATE, kiểm tra trùng/chỗ/thời gian/vé, price_paid |
| 07 | Hủy theo chủ sở hữu, 404/403, chặn hủy sự kiện đã qua |

Admin update/delete và hủy đăng ký cũng khóa dòng event, cùng thứ tự với đăng ký. Input dạng mảng/ngày sai không gây notice/ValueError. Upload đo dung lượng thật và kiểm tra cấu trúc ảnh, xử lý bù khi DB lỗi. Tách DB/session Lab 04, timezone DB/PHP đồng nhất. Thêm HelloController cho bài Router MiniShop. ClubHub có font local, nhãn lọc và mobile không tràn ngang.

Đã kiểm tra 23 ca entity, 106 ca HTTP/giao dịch và 20 ca deployment. Tranh chấp chỗ cuối chạy bằng hai tiến trình PHP với kết nối riêng; đây không phải thử tải hàng nghìn người. Ảnh chụp browser thật có thể chứa thêm sự kiện vừa tạo; schema ban đầu có 7 sự kiện.

Chưa có remote GitHub và chưa gửi email. E11 cần sinh viên bổ sung URL/ảnh repository sau khi push, cùng thông tin cá nhân trong báo cáo.
