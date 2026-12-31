# PHP Lab 04 - MiniShop MVC & ClubHub

Bài Lab 04 sử dụng PHP thuần (8.2+) và MySQL/MariaDB, không dùng framework, ORM hay Composer. Project gồm 2 ứng dụng tách biệt trong hai thư mục:

- `minishop-mvc`: Thực hành lại phần Instruction về OOP/MVC, Router, giỏ hàng, thanh toán qua interface và transaction đặt hàng.
- `clubhub`: Hoàn thiện bài Requirement từ starter của giảng viên — hệ thống quản lý sự kiện CLB và đăng ký 3 loại vé thông qua interface `TicketPricing`.

---

## 1. Hướng dẫn chạy

### Cách 1: Chạy bằng XAMPP
1. Copy thư mục `PHPLab04` vào `C:\xampp\htdocs\PHPLab04`.
2. Mở XAMPP Control Panel, bật **Apache** và **MySQL**.
3. Chạy file `setup.cmd` để tự động tạo 2 database: `phplab04_minishop` và `phplab04_clubhub`.
4. Truy cập `http://localhost/PHPLab04/` để chọn ứng dụng muốn xem.

> **Lưu ý:**
> - Nếu MySQL có mật khẩu hoặc dùng cổng khác mặc định, copy `config/config.example.php` thành `config/config.php` trong từng ứng dụng rồi sửa thông tin kết nối trước khi chạy `setup.cmd`. Script setup sẽ không ghi đè `config.php` đã có và không import lại schema nếu DB đã có bảng.
> - Apache cần bật `mod_rewrite` và `AllowOverride All` cho `htdocs` để `.htaccess` hoạt động (chuyển request vào `public/` và chặn truy cập trực tiếp `app/`, `config/`, `database/`). Không xóa `.htaccess` nếu gặp lỗi URL.

### Cách 2: Chạy bằng PHP built-in server (khuyên dùng nếu XAMPP chạy PHP < 8.2)
1. Vẫn bật **MySQL** trong XAMPP.
2. Chạy `setup.cmd` (hoặc `php tools/setup.php`) để tạo DB.
3. Chạy `run-clubhub.cmd` hoặc `run-minishop.cmd` (nếu PHP 8.2+ cài ở thư mục khác, set biến môi trường `LAB_PHP` trỏ tới `php.exe`), hoặc mở 2 terminal chạy trực tiếp:
   ```bat
   php -S localhost:8041 -t clubhub/public
   php -S localhost:8042 -t minishop-mvc/public
   ```
4. Truy cập:
   - **ClubHub:** `http://localhost:8041/`
   - **MiniShop:** `http://localhost:8042/`

*(Chỉ dùng thư mục `public/` làm document root, không chạy `-t .` ở gốc ứng dụng.)*

---

## 2. Tài khoản dùng thử

| Ứng dụng | Username | Mật khẩu | Quyền |
|---|---|---|---|
| Cả hai | `admin` | `Admin@123` | `admin` |
| Cả hai | `student` | `Student@123` | `user` |
| ClubHub | `binh` | `Student@123` | `user` |

Dữ liệu seed của ClubHub gồm 7 sự kiện (đủ 4 loại, có 1 sự kiện đã qua, sự kiện miễn phí và workshop sức chứa 2 đã đầy). Thời gian mẫu tính theo `NOW()` lúc khởi tạo.

---

## 3. Các chức năng đã hoàn thành (ClubHub)

- **Trang chủ & Danh sách:** Trang chủ hiển thị 3 sự kiện sắp diễn ra gần nhất; trang danh sách hỗ trợ tìm theo tên/địa điểm, lọc theo loại/thời gian, 3 kiểu sắp xếp và phân trang (6 sự kiện/trang).
- **Quản lý sự kiện (Admin CRUD):** Upload ảnh thật (JPG/PNG/WEBP, tối đa 2 MB), hiển thị lỗi dưới từng trường và giữ lại dữ liệu đã nhập. Chặn sửa sự kiện đã diễn ra, không cho giảm sức chứa dưới số người đã đăng ký, không cho xóa sự kiện đã có người đăng ký.
- **Tính giá vé (`TicketPricing`):**
  - Vé thường: giữ nguyên giá gốc (sự kiện miễn phí chỉ có loại này).
  - Vé sớm: giảm 20% nếu sự kiện có phí và còn ít nhất 7 ngày.
  - Vé nhóm: giảm 10% nếu sự kiện có phí và sức chứa từ 20 trở lên.
- **Đăng ký & Hủy vé:** Kiểm tra đăng ký trùng, kiểm tra quyền sở hữu khi hủy; dùng transaction kết hợp `FOR UPDATE` để chống vượt sức chứa khi nhiều người đặt cùng lúc. Lưu `price_paid` tại thời điểm đăng ký.
- **Thống kê & Bảo mật:** Admin xem danh sách người tham gia và tổng doanh thu. Sử dụng PDO prepared statements, `password_hash`, `session_regenerate_id` sau khi đăng nhập, kiểm tra CSRF cho POST, escape HTML đầu ra, trả về đúng mã HTTP (403/404/405/422) và redirect 303.

---

## 4. Kiểm tra (Testing) & Tài liệu

Chạy các script kiểm tra tự động:
```bat
C:\xampp\php\php.exe tests\entity_check.php
python tests\http_checks.py
python tests\deployment_check.py
```
- `http_checks.py` kiểm tra qua Apache tại `http://localhost/PHPLab04/`.
- `deployment_check.py` cần bật thêm 2 PHP server ở cổng `8041` và `8042`.
- Có thể đổi đường dẫn PHP / base URL qua biến môi trường `LAB_PHP` và `LAB_BASE`.

**Tài liệu & Nộp bài:**
- `docs/REPORT.md`: Báo cáo chi tiết (thiết kế, code chính, test matrix T01–T16, 10 tình huống, 15 câu lý thuyết và C1–C6).
- `docs/IMPLEMENTATION.md`: Ghi chú phần mở rộng từ starter.
- `docs/evidence/`: Ảnh chụp minh chứng kết quả chạy.
- `submission/`: File PDF báo cáo và file ZIP source code (không kèm `.git`). Có thể xuất lại PDF bằng lệnh `python tools/build_report.py`.
- `config/config.php` đã được đưa vào `.gitignore`, chỉ theo dõi `config.example.php`.

*Nguồn tham khảo: Tài liệu hướng dẫn và bộ starter MiniShop MVC / ClubHub do giảng viên cung cấp; font Manrope có license trong `assets/fonts/LICENSE.txt`.*
