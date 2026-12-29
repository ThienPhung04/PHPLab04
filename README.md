# PHP Lab 04 - MiniShop MVC và ClubHub

PHP thuần 8.2+, MySQL/MariaDB, không framework/ORM/Composer. Hai bài nằm trong hai folder độc lập:

- `minishop-mvc`: chạy lại Instruction, OOP/MVC, Router, giỏ hàng, thanh toán qua interface và giao dịch đặt hàng.
- `clubhub`: hoàn thành bài Requirement từ starter của thầy, quản lý sự kiện CLB và đăng ký ba loại vé qua interface TicketPricing.

## Chạy nhanh bằng XAMPP

1. Giải nén folder `PHPLab04` vào `C:\xampp\htdocs\PHPLab04`.
2. Bật Apache và MySQL từ XAMPP Control Panel.
3. Chạy `setup.cmd` để tạo hai DB riêng: phplab04_minishop và phplab04_clubhub.
4. Mở http://localhost/PHPLab04/ để chọn ứng dụng.

Nếu MySQL có mật khẩu/cổng khác, copy `config/config.example.php` thành `config/config.php` trong từng ứng dụng và sửa thông tin trước khi chạy setup. Công cụ không ghi đè config đã có, không nhập lại schema khi DB đã có bảng và không thay đổi mật khẩu tài khoản hiện hữu.

XAMPP cần mod_rewrite và AllowOverride All cho htdocs để .htaccess hoạt động. Hai tầng .htaccess chuyển URL vào public/ và chặn app/config/database. Không bật truy cập trực tiếp config bằng cách xóa .htaccess khi gặp lỗi URL. Có thể cấu hình VirtualHost DocumentRoot trỏ thẳng public/.

## Chạy bằng PHP built-in server

Vẫn cần bật MySQL. Sau setup, chạy `run-clubhub.cmd` hoặc `run-minishop.cmd`. Nếu PHP không nằm trong C:\xampp, đặt biến LAB_PHP trỏ đến php.exe của máy, hoặc dùng lệnh:

```bat
php tools/setup.php
php -S localhost:8041 -t clubhub/public
```

ClubHub: http://localhost:8041/ . Với MiniShop, chạy terminal khác: `php -S localhost:8042 -t minishop-mvc/public`, mở http://localhost:8042/ . Chỉ public/ được dùng làm document root. Không mở file PHP bằng nhấp đúp và không dùng `-t .` ở gốc ứng dụng.

## Tài khoản thử

| Ứng dụng | Username | Mật khẩu | Quyền |
|---|---|---|---|
| Cả hai | admin | Admin@123 | admin |
| Cả hai | student | Student@123 | user |
| ClubHub | binh | Student@123 | user thứ hai |

ClubHub seed có 7 sự kiện đủ 4 loại, một đã qua, các sự kiện miễn phí và workshop sức chứa 2 đã đầy. Ngày mẫu tính theo NOW() khi khởi tạo; để lâu sự kiện sẽ diễn ra tự nhiên, không tự đổi ngày khi refresh. Không import schema lại để reset dữ liệu đang dùng.

## Chức năng ClubHub

- Trang chủ lấy 3 sự kiện sắp diễn ra gần nhất; danh sách tìm tên/nơi, lọc loại/thời gian, 3 cách sắp xếp, 6 sự kiện/trang.
- Admin CRUD, ảnh thật JPG/PNG/WEBP tối đa 2 MB, lỗi dưới từng trường và giữ dữ liệu; không sửa sự kiện đã diễn ra, không giảm sức chứa dưới số đăng ký, không xóa sự kiện có người đăng ký.
- Vé thường bằng giá gốc; vé sớm giảm 20% khi còn ít nhất 7 ngày và có phí; vé nhóm giảm 10% khi có phí và sức chứa từ 20. Vé miễn phí chỉ có loại thường.
- Đăng ký/hủy, chống trùng, kiểm tra quyền sở hữu; transaction + FOR UPDATE chống vượt sức chứa. Giá price_paid lưu tại thời điểm đăng ký.
- Admin xem người tham gia và tổng doanh thu. PDO prepare, password hash, session ID mới sau login, POST/CSRF, escape HTML, HTTP 403/404/405/422 và redirect 303.

## Kiểm tra và tài liệu

```bat
C:\xampp\php\php.exe tests\entity_check.php
python tests\http_checks.py
python tests\deployment_check.py
```

HTTP checks dùng Apache tại http://localhost/PHPLab04/; deployment_check cần thêm hai PHP server ở 8041/8042. Kiểm tra tạo user/event riêng có prefix qa ngẫu nhiên và dọn riêng các bản ghi đó. Thử tranh chấp chỗ cuối dùng hai tiến trình PHP kết nối DB độc lập. Thông số PHP/base URL có thể đổi qua LAB_PHP/LAB_BASE; script dọn ảnh và screenshot cần sửa đường dẫn XAMPP/workspace nếu cài nơi khác.

`docs/REPORT.md` là báo cáo chỉnh sửa được, `docs/evidence/` là ảnh chụp thật. `submission/` có PDF và ZIP source. Báo cáo gồm thiết kế, các đoạn code chính, ma trận T01-T16, 10 tình huống, 15 câu lý thuyết và C1-C6. Tạo lại PDF bằng `python tools/build_report.py` với reportlab, Pillow và font Arial/Consolas Windows.

## Git và nộp bài

Folder làm việc có repository Git local; ZIP không chứa .git. `config/config.php` bị ignore, chỉ config.example.php được theo dõi. Chưa thêm remote/push. Điền MSSV, họ tên, lớp và link GitHub trong báo cáo, chụp repository/commit history sau khi push và xuất lại PDF.

Nguồn tham khảo: hai DOCX và MiniShop MVC/ClubHub Starter do giảng viên cung cấp. Ảnh sample do giảng viên cung cấp; font Manrope có giấy phép trong assets/fonts/LICENSE.txt. Phần mở rộng trên starter và các điều chỉnh được ghi trong docs/IMPLEMENTATION.md. Không chỉnh sửa các folder Lab 1-3.
