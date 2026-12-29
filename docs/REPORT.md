# BÁO CÁO PHP LAB 04

## OOP, MVC and Routing

**MiniShop MVC và ClubHub - Sự kiện câu lạc bộ sinh viên**

Họ tên: [tự điền]

MSSV: [tự điền] - Lớp: [tự điền]

GitHub repository: [tự điền URL repository Lab 04]

Báo cáo trình bày phần mẫu Instruction, phần vận dụng Requirement, thiết kế lớp, các đoạn code quan trọng, kết quả kiểm thử, 10 tình huống xử lý, 15 câu hỏi lý thuyết và 6 bài sửa code.

Nguồn đề và mã tham khảo: PHPLab04 - OOP MVC and Routing (Instruction), PHPLab04 - OOP MVC and Routing (Requirement), MiniShop MVC Source Code Instruction và ClubHub Starter TODO do giảng viên cung cấp. ClubHub được hoàn thiện trên starter chính thức, giữ core/view và các chức năng có sẵn làm nền, đồng thời bổ sung toàn bộ nhóm TODO 01-07 và các kiểm tra bổ sung. Ảnh sample do giảng viên cung cấp.

Môi trường thực nghiệm: Windows, PHP 8.2.12, MariaDB 10.4.32, Apache XAMPP và Chromium. Kết quả: 106 kiểm tra HTTP/giao dịch, 23 kiểm tra entity và 20 kiểm tra deployment đạt. Hình trong báo cáo chụp từ ứng dụng chạy thật trên localhost.

[PAGEBREAK]

## 1. MiniShop MVC - thực hiện lại bài mẫu

MiniShop dùng public/index.php làm front controller, autoload lớp, Router tự viết, Controller/Model abstract, entity Product, View/layout và các service. Giỏ hàng nằm trong session. Đặt hàng dùng PaymentMethod với hai implementation COD và chuyển khoản; OrderModel thực hiện trừ kho có điều kiện và tạo đơn trong cùng transaction.

### 1.1. Router và entity

Đã bổ sung HelloController để giữ bài thử giai đoạn 1. Kết quả HTTP thực tế: GET /hello và /hello/An trả 200; /abc trả 404; POST /hello trả 405, Allow: GET. Route /products/create đứng trước /products/{id}. Các ID sai hoặc không tồn tại trả 404.

![MiniShop: HelloController nhận tên từ tham số route](evidence/minishop-hello.png)

Kết quả chạy PHP CLI kiểm tra Product:

[INCLUDE:minishop-entity-results.txt]

Product đóng gói name/price/qty bằng private property; setter sai ném InvalidArgumentException và không thay giá trị cũ. fromInput gom lỗi theo trường thay vì chỉ dừng ở lỗi đầu tiên.

### 1.2. Đọc dữ liệu, quyền quản trị và upload

Danh sách tìm kiếm theo tên bằng placeholder và sắp xếp từ allowlist. Tìm “chuột” trả một sản phẩm. Student truy cập form thêm nhận 403; admin tạo sản phẩm có ảnh, sửa giá và xóa thành công. File văn bản giả ảnh .jpg bị từ chối. PDO dùng native prepares, utf8mb4, exception và associative fetch.

![MiniShop: tìm sản phẩm chuột](evidence/minishop-search.png)

![MiniShop: student bị chặn chức năng tạo sản phẩm](evidence/minishop-403.png)

![MiniShop: admin tạo thành công sản phẩm có ảnh upload](evidence/minishop-created.png)

### 1.3. Giỏ hàng và đặt hàng

Cart lưu product_id/qty trong session, tối đa 10 mỗi sản phẩm; số lượng 0 loại khỏi giỏ. Khi hiển thị và checkout, Model đọc lại thông tin sản phẩm. Sản phẩm hết kho không thêm mới được. OrderModel trừ kho bằng UPDATE có điều kiện qty >= số mua, kiểm tra rowCount, ghi orders/order_items rồi commit; lỗi rollback.

![MiniShop: giỏ hàng mẫu](evidence/minishop-cart.png)

![Checkout: COD 15.000 đ và chuyển khoản 0 đ khi tạm tính dưới 500.000 đ](evidence/minishop-checkout.png)

![Đơn hàng thực tế sau khi submit thành công](evidence/minishop-order.png)

Giá đơn lưu snapshot trong order_items. User chỉ xem đơn của mình, user khác trả 403. Bài kiểm thử xác nhận tồn kho giảm đúng một đơn vị sau checkout và admin xem được đơn. Hai phương thức tự tính phí qua cùng hợp đồng PaymentMethod, controller không rẽ nhánh theo mã thanh toán.

### 1.4. Deploy MiniShop

Trong XAMPP, folder ứng dụng đặt dưới htdocs/PHPLab04/minishop-mvc; .htaccess gốc chặn các thư mục nội bộ và chuyển request vào public/. Với PHP built-in server, chạy -t minishop-mvc/public. Cấu hình không được hiển thị khi truy cập bằng URL. Test deployment cũng kiểm tra schema và app/core/Database.php.

![MiniShop: URL cấu hình không truy cập được](evidence/minishop-config-blocked.png)

[PAGEBREAK]

## 2. ClubHub - thiết kế hệ thống

Khách xem sự kiện. Sinh viên đăng nhập chọn vé và đăng ký; xem/hủy lượt đăng ký của mình trước khi sự kiện diễn ra. Ban điều hành tạo/sửa/xóa sự kiện, upload ảnh bìa, xem danh sách người tham gia và doanh thu. Quy tắc nghiệp vụ được chia theo lớp thay vì viết toàn bộ trong mỗi trang PHP.

### 2.1. Schema và dữ liệu khởi tạo

| Bảng | Cột chính và ràng buộc |
|---|---|
| users | id, username/email UNIQUE, full_name, password_hash VARCHAR(255), role admin/user, created_at |
| events | id, title, description, category, location, start_at, capacity, price, image, created_by FK users ON DELETE SET NULL, created_at, updated_at |
| registrations | id, event_id FK events, user_id FK users, pricing, price_paid, created_at; UNIQUE(event_id,user_id) |

Quan hệ: user tạo nhiều events; user tham gia nhiều events thông qua registrations. Ràng buộc UNIQUE là lớp bảo vệ cuối cùng chống đăng ký trùng. Không cascade xóa đăng ký theo event; nghiệp vụ yêu cầu chặn xóa sự kiện đã có người đăng ký.

Schema seed có admin, student, binh; 7 sự kiện đủ academic/sport/art/volunteer. Có sự kiện đã qua, sự kiện miễn phí và workshop capacity=2 với hai đăng ký sẵn. Ngày dùng DATE_ADD/DATE_SUB(NOW()) khi khởi tạo; không hardcode tất cả sự kiện vào ngày đã qua. Screenshot có thêm sự kiện admin tạo trong quá trình minh chứng, khác số dòng seed ban đầu.

### 2.2. Cấu trúc và sơ đồ lớp

```text
Browser -> public/index.php -> Router -> Controller -> Model -> PDO
                                             |
                                             +-> View -> Layout -> HTML

Controller (abstract)
  +-- HomeController
  +-- AuthController
  +-- EventController
  +-- RegistrationController
Model (abstract)
  +-- EventModel
  +-- RegistrationModel
  +-- UserModel
TicketPricing (interface)
  +-- StandardPricing
  +-- EarlyBirdPricing
  +-- GroupPricing
Tickets -> danh sách TicketPricing -> price(Event)
Event: entity private; User: entity readonly
Database::connection(): một PDO dùng chung trong request
```

Controller đọc input, kiểm tra auth/CSRF và điều phối; không viết SQL hoặc HTML. Model chứa truy vấn và transaction; không render HTML. View chỉ hiển thị dữ liệu đã được truyền và dùng helper escape, không truy vấn DB trực tiếp. Entity chứa dữ liệu và quy tắc hợp lệ. Services chứa upload và chính sách vé.

### 2.3. Bảng route và quyền

| Method và URL | Action và quyền |
|---|---|
| GET / | HomeController@index, mọi người, 3 sự kiện sớm nhất |
| GET /events | EventController@index, mọi người |
| GET /events/create | EventController@create, admin |
| POST /events | EventController@store, admin + CSRF |
| GET /events/{id} | EventController@show, mọi người |
| GET /events/{id}/edit | EventController@edit, admin |
| POST /events/{id} | EventController@update, admin + CSRF |
| POST /events/{id}/delete | EventController@destroy, admin + CSRF |
| GET /events/{id}/attendees | EventController@attendees, admin |
| POST /events/{id}/register | RegistrationController@store, đăng nhập + CSRF |
| GET /my-events | RegistrationController@index, đăng nhập |
| POST /registrations/{id}/cancel | RegistrationController@cancel, chủ lượt đăng ký + CSRF |
| GET/POST /register, /login | AuthController, form/submit |
| POST /logout | AuthController@logout, CSRF |

Mã khai báo route đầy đủ, dùng để đối chiếu E01:

[INCLUDE:../clubhub/config/routes.php]

## 3. Front controller và Router

public/index.php định nghĩa BASE_PATH, timezone, autoload theo thư mục core/models/controllers/services/tickets; nạp helpers, mở session, xác định BASE_URL, nạp route và dispatch. Autoload chỉ nạp lớp khi được sử dụng; không cần require thủ công tất cả file. Lỗi không dự kiến ghi log server và trả thông báo chung.

Session hai ứng dụng có tên riêng để không dùng chung trạng thái đăng nhập/giỏ hàng. Cookie HttpOnly, SameSite=Lax và Secure khi có HTTPS. Sau login đổi session ID và token CSRF. Auth đọc user từ DB một lần trong mỗi request để role có hiệu lực mới.

Router tách path khỏi query string, bỏ base URL, chuẩn hóa dấu /. Mẫu /events/{id}/edit được chuyển thành biểu thức tương đương #^/events/([^/]+)/edit$#D. Các phần tĩnh được preg_quote. ^ và $ buộc khớp toàn đường dẫn; [^/]+ không nuốt qua nhiều segment. Route cụ thể create được khai báo trước route id. Nếu URL có route ở method khác, trả 405 cùng Allow; không route trả 404.

![ClubHub: 404 với ID không tồn tại](evidence/clubhub-404.png)

![ClubHub: GET vào endpoint xóa chỉ nhận POST trả 405](evidence/clubhub-405.png)

Chỉ public/ là document root khi dùng PHP server; Apache triển khai thư mục con dùng .htaccess gốc chặn app/config/database/tests và chuyển phần còn lại vào public/. File .htaccess trong public chuyển URL động vào index.php, tài nguyên tĩnh được phục vụ bình thường. Không để project root làm web root khi chạy php -S.

![XAMPP: URL config/config.php bị chặn](evidence/clubhub-config-blocked.png)

![PHP built-in server: cấu hình nằm ngoài document root](evidence/clubhub-php-server-blocked.png)

## 4. Entity, lớp nền và Model

### 4.1. Event và encapsulation

Event có title, description, category, location, startAt, capacity, price private. Getter trả dữ liệu; setter kiểm tra trước khi gán. setPrice(-5) ném InvalidArgumentException nên giá không đổi. setCapacity không chỉ kiểm tra 1-1000 mà còn không được thấp hơn registered. User dùng constructor promotion với readonly properties vì đối tượng user đã đọc trong request không cần chỉnh trực tiếp.

```php
public function setPrice(int $v): void {
    self::guard(self::priceError($v));
    $this->price = $v;
}
public function setCapacity(int $v): void {
    self::guard(self::capacityError($v, $this->registered));
    $this->capacity = $v;
}
public function seatsLeft(): int {
    return max(0, $this->capacity - $this->registered);
}
```

fromInput kiểm tra tiêu đề 3-150, mô tả 10-2000, địa điểm 3-150, category allowlist, ngày datetime-local thật và tương lai, capacity 1-1000 và price 0-1.000.000. DateTime được tạo sau regex định dạng; kiểm tra round-trip để loại ngày 30/02 và chuỗi byte NUL. Các lỗi được gom vào array để form hiển thị cùng lúc. fromRow khôi phục dữ liệu lịch sử nên vẫn cho đọc sự kiện đã qua; kiểm tra ngày tương lai nằm ở đường tạo/sửa dữ liệu từ form và setter thời gian.

### 4.2. Controller/Model abstract và PDO dùng chung

Controller cung cấp protected view/redirect/toId cho lớp con. protected tránh Router gọi nhầm helper nội bộ như action. Model giữ protected PDO $db và static $table; findRow/delete dùng static::$table để truy cập bảng do lớp con khai báo. Cả hai abstract nên không tạo instance trực tiếp.

Database final có private constructor và static ?PDO. connection khởi tạo một lần trong request với DSN utf8mb4, ERRMODE_EXCEPTION, FETCH_ASSOC, native prepares; các model nhận đúng cùng một object PDO. Timezone DB được đặt +07:00 một lần ngay sau kết nối để NOW() thống nhất với PHP Asia/Ho_Chi_Minh.

### 4.3. EventModel

search dùng WHERE tham số hóa cho title OR location, lọc category từ whitelist và start_at > NOW() khi upcoming. Sort được chọn từ ba biểu thức cố định, thêm id để ổn định khi trùng giá/thời gian. COUNT và LIMIT/OFFSET phục vụ 6 sự kiện/trang, bind số nguyên, clamp page và giữ query filters trong liên kết.

find/upcoming đọc số đăng ký bằng subquery COUNT, chuyển từng row thành Event. attendees JOIN users để lấy danh tính; tổng doanh thu dùng giá snapshot price_paid. update/delete còn kiểm tra lại quy tắc trong transaction sau khi khóa event, tránh việc controller đã kiểm tra nhưng dữ liệu đổi trước lúc ghi.

### 4.4. RegistrationModel và tranh chấp chỗ cuối

Trình tự register: beginTransaction, SELECT event FOR UPDATE, đếm đăng ký, dựng Event, kiểm tra ngày, trùng user, hết chỗ và isAvailable; INSERT pricing/price_paid, lấy ID, commit. Throwable làm rollback trước khi ném lại. UNIQUE(event_id,user_id) bảo vệ trùng ở DB.

```php
$stmt = $this->db->prepare('SELECT * FROM events WHERE id = ? FOR UPDATE');
$stmt->execute([$eventId]);
$row = $stmt->fetch();
if (!$row) throw new DomainException('Sự kiện không tồn tại.');
$row['registered'] = $this->countFor($eventId);
$event = Event::fromRow($row);
// Các kiểm tra ngày, trùng, chỗ còn và isAvailable nằm sau khóa.
$stmt = $this->db->prepare('INSERT INTO registrations
    (event_id, user_id, pricing, price_paid) VALUES (?, ?, ?, ?)');
$stmt->execute([$eventId, $userId, $pricing->code(), $pricing->price($event)]);
```

Hai tiến trình PHP riêng cùng đăng ký một sự kiện capacity=1: kết quả một thành công, một bị từ chối hết chỗ, DB đúng một dòng. Update capacity, delete event và cancel cũng khóa cùng event trước khi ghi để giữ cùng thứ tự khóa. Thử này xác nhận tranh chấp hai kết nối, không phải benchmark tải lớn.

## 5. Controller và View

### 5.1. Danh sách, chi tiết và trạng thái

Trang chủ hiển thị 3 sự kiện sắp diễn ra gần nhất. Danh sách mặc định chỉ upcoming; when=all hiện cả quá khứ. Chi tiết thể hiện loại, ngày d/m/Y H:i, địa điểm, giá gốc, đăng ký/capacity và chỗ còn. Đã qua hoặc đầy không có form đăng ký. Miễn phí hiển thị rõ thay vì coi là thiếu giá.

![Trang chủ ClubHub với ba sự kiện gần nhất](evidence/clubhub-home.png)

![Danh sách sự kiện có tìm kiếm, lọc và phân trang](evidence/clubhub-events.png)

![Workshop đủ 2/2 người, không hiện form đăng ký](evidence/clubhub-full.png)

### 5.2. Form admin và upload

store/update bắt đầu bằng Auth::requireRole('admin') và Csrf::verify. Dữ liệu lỗi trả 422, giữ giá trị và in lỗi dưới từng trường. Thành công dùng PRG 303 sang /events/{id}. Khi update giữ ảnh cũ nếu không chọn mới; ảnh mới chỉ thay DB sau validate; DB lỗi dọn ảnh mới, DB thành công mới xóa ảnh cũ.

ImageUploader có năm cửa: trạng thái/is_uploaded_file; dung lượng thật 1 byte đến 2 MB; MIME finfo cùng getimagesize, chỉ JPG/PNG/WEBP; tên random32hex và đuôi do MIME quyết định; move_uploaded_file vào thư mục cố định. uploads/.htaccess chặn script. Không dùng tên/type do client gửi để xác định ảnh hợp lệ.

![Form admin trả 422 với nhiều lỗi dưới trường](evidence/clubhub-validation.png)

![File văn bản đổi đuôi JPG bị từ chối](evidence/clubhub-upload-rejected.png)

![Tạo sự kiện thành công có ảnh và chuyển sang chi tiết](evidence/clubhub-created.png)

![Không giảm sức chứa dưới số người đã đăng ký](evidence/clubhub-capacity-rejected.png)

### 5.3. Hủy theo quyền sở hữu và quản trị người tham gia

RegistrationController::cancel yêu cầu đăng nhập, CSRF, ID hợp lệ và tìm thấy row; không phải user_id của session trả 403. Model kiểm tra lại thời gian/quyền khi đang giữ khóa, chỉ xóa khi chưa diễn ra. my-events chỉ listFor user hiện tại, sự kiện đã qua không có nút hủy.

![User B gửi POST hủy lượt của A: server trả 403](evidence/clubhub-cancel-403.png)

![Sự kiện của tôi: vé sớm 80.000 đ, vé nhóm 45.000 đ và sự kiện đã qua](evidence/clubhub-my-events.png)

![Admin xem người tham gia và doanh thu từ price_paid](evidence/clubhub-attendees.png)

### 5.4. Giao diện thích ứng

Giao diện CSS thuần, Manrope local, nhãn input và select, focus nhìn được, bố cục thẻ 3/2/1 cột. Đã đo document.scrollWidth không vượt innerWidth ở 390 px. Các bảng có vùng cuộn ngang riêng.

![ClubHub tại chiều rộng màn hình 390 px](evidence/clubhub-mobile.png)

## 6. Interface và đa hình

[INCLUDE:../clubhub/app/services/tickets/TicketPricing.php]

StandardPricing luôn áp dụng, giá gốc. EarlyBirdPricing chỉ khi price>0 và now <= startAt-7 ngày, giá intdiv(price*80,100). GroupPricing chỉ price>0 và capacity>=20, giá intdiv(price*90,100). Free chỉ có StandardPricing với giá 0. Tickets đăng ký object theo code, find trả implementation hợp lệ, availableFor lọc qua isAvailable.

```php
// View không cần biết loại class cụ thể.
foreach ($tickets as $code => $t) {
    // label và price được dispatch qua TicketPricing.
    $label = $t->label();
    $amount = $t->price($event);
}
// Model tính giá tại thời điểm thực sự đăng ký, sau khi khóa event.
$paid = $pricing->price($event);
```

Không có if/else theo mã vé trong controller/model/view. Gửi ticket=early bằng request giả cho sự kiện còn 3 ngày vẫn bị từ chối bởi Model; ẩn radio trên View không phải lớp bảo vệ. Đổi giá gốc sau đăng ký không cập nhật price_paid cũ.

![Sự kiện còn khoảng 30 ngày: ba implementation trả ba mức giá](evidence/clubhub-ticket-prices.png)

## 7. Test Matrix và đối chiếu evidence

106 ca HTTP/giao dịch đạt; 23 ca entity đạt; 20 ca deployment đạt. Các assertion, Expected/Actual và trạng thái máy đọc được nằm trong test-results.json, deployment-results.json, entity-results.txt. PHP lint được lưu trong php-lint.txt. Kiểm thử tạo tài khoản/event riêng và dọn dữ liệu của ca thử, không reset seed.

| ID | Input và Expected | Actual, Result và Evidence |
|---|---|---|
| T01 | GET /events, chỉ upcoming, 6/trang | Đúng, past bị loại; PASS, clubhub-events |
| T02 | category=sport, when=all | 2 sự kiện thể thao seed; PASS, clubhub-filter |
| T03 | category=x' OR 1=1 | Bỏ giá trị lạ, không lỗi SQL; PASS JSON |
| T04 | /events/abc, /events/999999 | 404; PASS, clubhub-404 |
| T05 | GET /events/1/delete | 405, Allow POST; PASS, clubhub-405 |
| T06 | Student create/attendees | 403 ở cả hai; PASS, clubhub-user-403 |
| T07 | Quá khứ, capacity0, price-5 | 422, nhiều lỗi dưới trường; PASS, clubhub-validation |
| T08 | fake-image.jpg làm ảnh | 422, bị từ chối; PASS, clubhub-upload-rejected |
| T09 | Vé early còn 30 ngày, base100000 | price_paid80000; PASS, clubhub-my-events |
| T10 | Giả early khi còn 3 ngày | Không INSERT, thông báo không áp dụng; PASS JSON |
| T11 | Đăng ký hai lần cùng event | Chỉ một row; PASS JSON |
| T12 | Đăng ký full hoặc past | Không thêm row; PASS, clubhub-full và JSON |
| T13 | User B POST hủy của A | 403, row còn; PASS, clubhub-cancel-403 |
| T14 | Admin capacity nhỏ hơn count | 422; PASS, clubhub-capacity-rejected |
| T15 | Xóa event có đăng ký | Redirect báo lỗi, event còn; PASS JSON |
| T16 | config URL cả Apache/php-S | 404, không có nội dung cấu hình; PASS, hai ảnh blocked |

Kiểm tra thêm: ngày không tồn tại/NUL/mảng, role giả lúc đăng ký, hash, session rotation, CSRF, snapshot giá sau admin sửa, người khác không thấy my-events, hủy quá khứ, thay ảnh dọn ảnh cũ, xóa ảnh cùng row, race chỗ cuối, MiniShop giỏ/checkout/tồn kho/ownership và CRUD.

| Evidence | Nơi giải thích và chứng cứ |
|---|---|
| E01 | Toàn bộ routes ở mục 2.3; tạo sự kiện thành công ở 5.2 |
| E02 | Front controller/public root mục 3, hai ảnh cấu hình bị chặn và mã public/index.php |
| E03 | Private/setter/fromInput mục 4.1, entity-results.txt và Event.php |
| E04 | Controller/Model abstract mục 4.2; sơ đồ lớp mục 2.2 |
| E05 | Database singleton mục 4.2, kiểm tra cùng PDO object đạt |
| E06 | Interface/ba implementation/Tickets, mục 6 và ảnh giá khác nhau |
| E07 | RegistrationModel::register, khóa/transaction/exception mục 4.4 và race test |
| E08 | cancel và ảnh POST403, mục 5.3 |
| E09 | 422/create303 và ảnh thật, mục 5.2 |
| E10 | My-events/attendees và snapshot price_paid, mục 5.3/6 |
| E11 | README và Git local đã có. Cần bổ sung URL/ảnh GitHub và commit history sau khi sinh viên push. |

Các đoạn code là trích từ file nguồn hoặc rút gọn có chú thích; ảnh màn hình là ảnh ứng dụng thật. Chưa có ảnh GitHub vì chưa cấu hình remote, không sử dụng ảnh giả cho minh chứng này.

[PAGEBREAK]

## 8. Problem Solving - 10 tình huống

### 2.1. /events/create bị hiểu là id

Router duyệt theo thứ tự, {id} khớp một segment bất kỳ nên route động trước sẽ gọi show('create'), sau đó báo không tìm thấy event. Cách 1: route cụ thể trước route tham số, như routes.php hiện tại; đơn giản và áp dụng cho slug nhưng phụ thuộc trật tự. Cách 2: compiler quy định id chỉ [0-9]+; giảm trùng tên nhưng cần phân biệt tham số id với slug/name, không thay mọi placeholder bằng số. Kiểm thử /events/create với admin phải 200 và /events/abc phải 404; GET delete vẫn 405.

### 2.2. Controller quá nhiều trách nhiệm

Chuyển SQL/filter/paging sang EventModel::search, HTML sang events/index và _card, quy tắc giá sang TicketPricing. index chỉ đọc allowlist, gọi search và render. Ví dụ rút gọn:

```php
public function index(): void {
    $q = trim(input_text($_GET, 'q'));
    $category = input_text($_GET, 'category');
    if (!isset(Event::CATEGORIES[$category])) $category = '';
    $sort = input_text($_GET, 'sort', 'soonest');
    $when = input_text($_GET, 'when') === 'all' ? 'all' : 'upcoming';
    $page = max(1, (int)input_text($_GET, 'page', '1'));
    $result = $this->events->search($q,$category,$when!=='all',$sort,$page,6);
    $this->view('events/index', compact('q','category','sort','when') + $result);
}
```

Kiểm thử lại lọc, phân trang và giá; quét code không còn SQL/HTML trong controller. Dữ liệu sort vẫn được allowlist tại Model.

### 2.3. Capacity public nhận giá trị 0

Gán thẳng bỏ qua nghiệp vụ, khiến event không hợp lệ hoặc ít chỗ hơn số đăng ký. Đổi property thành private, setCapacity gọi guard trước khi gán. Test setCapacity(0), setCapacity(registered-1) phải ném InvalidArgumentException; gán $event->capacity=0 từ ngoài phải Error. Entity checks đã thử cả setter sai và truy cập private.

### 2.4. Hai người lấy chỗ cuối

Không khóa: A COUNT thấy 0/1, B cũng thấy 0/1, cả hai INSERT dẫn đến 2/1. beginTransaction và SELECT event FOR UPDATE tuần tự hóa việc kiểm tra/chèn trên cùng event; COUNT nằm sau khóa, rollback mọi lỗi. UNIQUE(event_id,user_id) chặn cùng một user đăng ký hai lần, không thay thế khóa capacity giữa hai user khác nhau. Hai worker riêng đã cho đúng một thành công.

### 2.5. Thêm vé thành viên miễn phí

Cách if/else rải rác phải sửa EventController::show, RegistrationController::store, RegistrationModel::register, views/events/show.php và mapping nhãn ở registrations/attendees; dễ bỏ sót một nơi. Cách đa hình: thêm services/tickets/MemberPricing.php implements TicketPricing và một dòng đăng ký trong Tickets::all; controller/view/model giữ nguyên lời gọi isAvailable/price. Đó là mở rộng qua implementation mới thay vì sửa hàng loạt code điều phối.

“Thành viên” cần nguồn quyền tin cậy từ DB, không từ hidden input. Nếu hệ thống chưa có dữ liệu membership thì phải bổ sung schema, User/UserModel hoặc service phân quyền; interface nhận Event không tự biết ai là thành viên. Có thể inject membership policy vào MemberPricing khi registry tạo object. Test member được 0đ, non-member bị từ chối cả khi tự gửi code=member. Đây là phương án mở rộng, chưa thêm vé thứ tư vào bản ba vé yêu cầu.

### 2.6. Giả radio early bằng DevTools

View chỉ giúp UX. RegistrationController tìm code qua Tickets::find; RegistrationModel sau khi khóa và dựng Event kiểm tra !$pricing->isAvailable($event) rồi throw DomainException. Đây là dòng bảo vệ chính. Ca T10 gửi early cho event còn 3 ngày trả thông báo không áp dụng và không có INSERT.

### 2.7. Thiếu .htaccess gốc trên XAMPP

Khi project root là web root, schema.sql hoặc file tĩnh trong app/config có thể được tải; file PHP thường được thực thi thay vì hiện source nhưng không vì thế mà cho phép lộ các file liên quan. URL đẹp không được rewrite, link helper và CSS cũng có thể sai base hoặc 404. Khắc phục phục hồi .htaccess và AllowOverride/mod_rewrite; phương án độc lập tốt hơn là VirtualHost DocumentRoot trỏ public/. Test config, schema, app bằng cả Apache và php -S; không chỉ thử trang chủ.

### 2.8. Đổi giá sau đăng ký

Nếu nhân giá hiện tại 150.000 với số người thì người từng trả 80.000/100.000 bị tính sai doanh thu. registrations.price_paid lưu snapshot bằng implementation tại lúc đăng ký; attendees cộng cột này, không tính lại theo Event.price. Test đã đổi base100000 thành150000 và xác nhận lượt early cũ vẫn80000.

### 2.9. Hủy bằng link GET

GET có thể bị browser prefetch/crawler kích hoạt, đưa URL ra lịch sử và dễ gây thao tác ngoài ý muốn qua CSRF. Đổi route thành POST, form token ngẫu nhiên và verify server; kiểm tra owner và thời gian. GET vào endpoint POST trả405/AllowPOST. Test thiếu token403 và userB có token hợp lệ vẫn403.

### 2.10. Mỗi model tạo PDO riêng

Trang dùng ba model có thể mở ba kết nối và không chia sẻ cùng transaction; cấu hình lặp gây lệch khi đổi mật khẩu. Model constructor nhận Database::connection, một static PDO/request; cấu hình ở một file. Không hiểu singleton này là một kết nối toàn bộ mọi tiến trình: mỗi request/process vẫn có vòng đời riêng. Test so sánh identity hai lần connection là cùng object; race test dùng hai process nên hai kết nối độc lập.

## 9. Interview Questions

### Q01. Class, object và $this

Class định nghĩa dữ liệu/hành vi; object là instance có trạng thái riêng. new Event(...) tạo một event cụ thể. $this trỏ tới object hiện tại trong method không static; $this->price là giá của event đó, không phải biến chung cho mọi event.

### Q02. public, protected, private

public được gọi từ ngoài; protected dùng trong class và lớp kế thừa; private giới hạn trong class khai báo. Controller::view protected là helper cho controller con, không phải action Router công khai.

### Q03. Encapsulation

Giấu trạng thái và bắt thay đổi đi qua API giữ invariant. Setter kiểm tra trước khi gán, private ngăn code ngoài bỏ qua quy tắc; getter chỉ đọc. Property public cho phép gán capacity=-10 dù form có validate.

### Q04. Constructor promotion

```php
public function __construct(private int $capacity) {}
// Tương đương về khai báo và gán cơ bản:
private int $capacity;
public function __construct(int $capacity) { $this->capacity = $capacity; }
```

Hai đoạn là hai cách viết thay thế, không đặt cùng trong một class. Promotion không tự validate; quy tắc vẫn cần được gọi rõ ràng.

### Q05. extends và abstract

Kế thừa tái sử dụng hành vi/nền tảng chung. EventController extends Controller có view/redirect/toId; EventModel extends Model có $db/findRow/delete. Abstract không được new trực tiếp, thích hợp khi lớp chỉ là nền dùng chung chứ không phải thực thể có ý nghĩa độc lập.

### Q06. static, self và static::

Property thường thuộc mỗi object; static thuộc class trong vòng đời thực thi. self:: gắn lớp nơi method được định nghĩa; static:: dùng late static binding theo lớp gọi. Model dùng static::$table để EventModel tìm events thay vì bảng rỗng của Model.

### Q07. Interface và abstract class

Interface mô tả hợp đồng method; abstract class có thể có state và implementation dùng chung. Class chỉ extends một lớp nhưng implements nhiều interface. TicketPricing có bốn method; các loại vé có implementation độc lập.

### Q08. Đa hình

Một lời gọi theo cùng hợp đồng có hành vi khác tùy object thực. $pricing->price($event) trong RegistrationModel có thể chạy StandardPricing, EarlyBirdPricing hoặc GroupPricing mà Model không biết class cụ thể.

### Q09. readonly

Readonly property được khởi tạo một lần theo phạm vi cho phép và không gán lại. User là snapshot danh tính trong request nên phù hợp; Event cần sửa qua setter nên các field nội dung không readonly. Readonly không đồng nghĩa mọi object được tham chiếu bên trong cũng bất biến sâu.

### Q10. Exception và danh sách lỗi form

Setter ném exception để code gọi trực tiếp không tạo trạng thái sai. Form cần báo tất cả lỗi cùng lúc; fromInput kiểm tra từng field, trả [null,errors] khi sai, chỉ new Event khi toàn bộ hợp lệ. Tránh catch lỗi đầu tiên rồi làm người dùng submit nhiều lần.

### Q11. MVC

Model quản lý dữ liệu/truy vấn/nghiệp vụ persistence; View render dữ liệu có escape; Controller điều phối request/quyền/CSRF và chọn view/redirect. Không đặt SELECT trong template, không echo thẻ HTML trong Model hoặc ghép SQL trong action.

### Q12. Front controller

Một điểm vào public/index.php xử lý bootstrap rồi Router chọn action. So với Lab03 mỗi trang một file PHP, MVC gom khởi tạo, quyền truy cập hạ tầng và xử lý URL, tách view/model khỏi controller để dễ kiểm thử và mở rộng.

### Q13. Regex route

/events/{id}/edit tương đương #^/events/([^/]+)/edit$#D. ^/$ chống khớp substring như /x/events/1/edit/extra. [^/]+ chỉ một segment; Controller kiểm tra ID nguyên dương sau khi Router tách tham số.

### Q14. HTTP và redirect

404 khi không route, ID sai hoặc resource không có; 405 khi đúng URL nhưng method không cho phép, có Allow; 403 khi đã xác thực nhưng thiếu quyền hoặc CSRF sai; khách vào hành động cần login được 303 tới /login. Form sai trả422, login sai401, POST thành công303 để tải lại GET không submit lặp.

### Q15. Autoload

spl_autoload_register đăng ký callback chạy khi PHP cần class/interface chưa nạp. Callback ánh xạ tên class tới file trong danh sách folder cố định. Tên file/class phải khớp, chú ý hoa thường khi chuyển Windows sang Linux. Không biến đường dẫn file từ request thành lệnh require tùy ý.

### C1. Regex không neo và nuốt nhiều segment

(.+) có thể ăn qua /, còn thiếu ^/$ làm route khớp cả URL có tiền/hậu tố. Bản sửa tách các phần tĩnh, quote chúng và chỉ thay placeholder bằng một segment; controller vẫn validate ID.

```php
$parts = preg_split('/(\{\w+\})/', $pattern, -1, PREG_SPLIT_DELIM_CAPTURE);
$regex = '#^' . implode('', array_map(
    static fn(string $part): string => preg_match('/^\{\w+\}$/D', $part)
        ? '([^/]+)' : preg_quote($part, '#'), $parts
)) . '$#D';
if (preg_match($regex, $path, $params)) {
    array_shift($params);
    (new $class())->$action(...$params);
}
```

### C2. Sửa encapsulation

```php
final class EventExample {
    private int $capacity;
    public function __construct(int $capacity) { $this->setCapacity($capacity); }
    public function capacity(): int { return $this->capacity; }
    public function setCapacity(int $value): void {
        if ($value < 1 || $value > 1000) throw new InvalidArgumentException('Sức chứa 1-1000.');
        $this->capacity = $value;
    }
}
```

Đây là ví dụ rút gọn; class Event thực tế còn title/price cùng getter/setter và kiểm tra registered. Không chỉ đổi private rồi bỏ constructor khởi tạo trạng thái.

### C3. Model truy vấn sai bảng

Đổi đúng một từ self thành static: 'SELECT * FROM ' . static::$table . ' WHERE id = ?'. Late static binding lấy events của EventModel thay vì thuộc tính khai báo ở Model. Tên bảng do code khai báo, không nhận trực tiếp từ người dùng.

### C4. Controller sai MVC và nối ID vào SQL

```php
public function show(string $id): void {
    $event = $this->findOr404($id);
    $this->view('events/show', [
        'title'=>$event->title(), 'event'=>$event,
        'mine'=>Auth::user() ? (new RegistrationModel())->findFor($event->id(),Auth::user()->id) : null,
        'tickets'=>Tickets::availableFor($event),
    ]);
}
```

findOr404 gọi Model chuẩn bị SQL; View escape title, render ticket qua interface. Không new PDO hoặc echo HTML trong action. Không nối $id vào query; không tính giảm giá bằng if/else ở controller.

### C5. Class không tuân thủ interface

Thiếu label/isAvailable và chữ ký price không có return int làm PHP không nạp được class. Kiểu trả float do nhân 0.8 cũng không phù hợp hợp đồng integer. Bản sửa đầy đủ:

```php
final class EarlyBirdExample implements TicketPricing {
    public function code(): string { return 'early'; }
    public function label(): string { return 'Vé sớm'; }
    public function isAvailable(Event $event): bool {
        return $event->price() > 0
            && new DateTimeImmutable() <= $event->startAt()->modify('-7 days');
    }
    public function price(Event $event): int { return intdiv($event->price()*80,100); }
}
```

### C6. Biến $data bị trùng tên khi extract

Tham số $data của render đã tồn tại. extract(...,EXTR_SKIP) bỏ qua key data nên View nhận array bao ngoài thay vì data form. Đổi tên biến nội bộ thành tiền tố __ và vẫn dùng EXTR_SKIP:

```php
public static function render(string $__view, array $__vars = []): string {
    extract($__vars, EXTR_SKIP);
    ob_start();
    require BASE_PATH . '/app/views/' . $__view . '.php';
    return ob_get_clean();
}
```

View::render hiện tại còn layout và kiểm tra file tồn tại. Test form edit cho thấy giá trị cũ hiện đúng, form lỗi vẫn giữ input.

## 10. GitHub, nộp bài và giới hạn

README đã có hướng dẫn XAMPP/PHP built-in server, setup DB từ đầu, tài khoản, kiểm thử và cách tạo lại PDF. config.php không được Git theo dõi; config.example.php có sẵn. Git local có commit ứng dụng và commit kiểm thử/tài liệu. Không đưa .git vào gói source ZIP.

URL GitHub: [tự điền]. Ảnh repository và commit history: [bổ sung sau khi push]. Thông tin cá nhân giữ placeholder theo yêu cầu để sinh viên tự điền. Chưa gửi email hoặc push remote; không tính E11 là đã có ảnh GitHub.

Theo Requirement: tiêu đề email MSSV_HoTenSinhVien_PHP-Lab04, người nhận tuantran261083course@gmail.com, deadline 31/12/2026, PDF cùng mẫu tên. Email ghi phần đã làm/thiếu, phần mở rộng và lý do nếu trễ. Source nằm trên repository của sinh viên; không gửi source qua email nếu thầy không yêu cầu. Mẫu email và checklist trong docs/SUBMISSION.md.

Bản hiện tại phục vụ thực hành local. Chưa có rate limit login, xác minh email, quên mật khẩu, hoàn tiền hay kết nối cổng thanh toán thật. Vé nhóm theo đề là mức giá theo sức chứa, không thực hiện mua nhiều suất trong một đăng ký. Muốn triển khai công khai cần HTTPS, tài khoản DB quyền phù hợp và thay tài khoản demo. Những mục này là hướng phát triển, không được nhận là đã triển khai.
