# Finance Dashboard

<a href="kaitovu.site">Live Demo</a>

Ứng dụng quản lý tài chính cá nhân (Flask) — dashboard, tài khoản, giao dịch, khoản nợ.

## Tổng quan

Đây là một project Flask nhỏ để theo dõi tài khoản, giao dịch và các khoản vay. Giao diện dùng template Jinja + CSS/JS tĩnh.

Một vài điểm nổi bật:
- Hiển thị tổng số dư, biểu đồ thu/chi, danh sách giao dịch.
- Quản lý tài khoản, giao dịch, khoản vay (thêm/sửa/xóa).
- Nhắc nhở khoản nợ (overdue / due_soon) trên trang Dashboard.
- Popover "virtual card" trên trang quản lý tài khoản khi nhấn `Sửa` (đã được thêm vào template).

## Yêu cầu

- Python 3.9+ (được phát triển/test trên Windows)
- pip

Gói Python cần thiết được liệt kê trong `requirements.txt`.

## Cài đặt (PowerShell, Windows)

Mở PowerShell và chạy các lệnh sau từ thư mục gốc của repository:

```powershell
# Tạo virtual environment
python -m venv .venv
# Kích hoạt (PowerShell)
.\.venv\Scripts\Activate.ps1
# Cài dependencies
pip install -r requirements.txt
```

## Chạy ứng dụng (phát triển)

Thiết lập biến môi trường và chạy Flask:

```powershell
$env:FLASK_APP = "app.py"
$env:FLASK_ENV = "development"
flask run --host=0.0.0.0 --port=5000
```

Mở trình duyệt tới: http://127.0.0.1:5000

Nếu bạn dùng CMD thay vì PowerShell, thay `Activate.ps1` bằng `.\ .venv\Scripts\activate` (CMD) hoặc dùng tương ứng trên bash/macOS.

## Cấu hình

Một số cấu hình quan trọng nằm trong `config.py` hoặc `instance/` (nếu có):

- `LOAN_REMINDER_DAYS` — số ngày dùng để tính "sắp đến hạn" trên Dashboard (mặc định 7).

## Vị trí mã liên quan

Để nhanh chóng tìm phần xử lý nhắc nhở khoản nợ và popover tài khoản:

- Nhắc nhở khoản nợ (business logic): `src/application/services/dashboard_application_service.py` (hàm `get_loan_reminders`).
- Controller / template data: `src/presentation/web/controllers/dashboard_controller.py`.
- Template hiển thị nhắc nhở: `templates/dashboard.html`.
- Popover "virtual card" cho trang quản lý tài khoản: `templates/accounts.html` (JS nhỏ đã được thêm vào cuối file để mở/đóng popover trên click).

## Ghi chú kỹ thuật

- Template sử dụng Jinja; một vài chỗ (ví dụ `{{ income_vs_expenses_data | tojson }}`) nhúng JSON vào JavaScript — nếu linter tĩnh báo lỗi, đó thường là báo nhầm do tệp chưa được render.
- So sánh ngày giờ trong `get_loan_reminders` dùng `datetime.now()`; nếu bạn cần hỗ trợ timezone, cân nhắc dùng `zoneinfo`/`pytz` và lưu rõ ràng datetime có tzinfo.

## Kiểm thử

Hiện repository không chứa test tự động. Đề xuất:
- Thêm unit tests cho `get_loan_reminders` (happy path, fully paid loan, fallback legacy path).

## Phát triển & đóng gói

- Tuân theo chuẩn Flask + virtualenv.
- Khi deploy, sử dụng WSGI server (gunicorn/uwsgi) và cấu hình biến môi trường phù hợp.

## Troubleshooting

- Lỗi template Jinja hiển thị trong editor/IDE (linter): chạy app thực tế để kiểm tra render. Hầu hết lỗi là false positive do linter JS/HTML không hiểu Jinja.
- Nếu Flask không khởi động: kiểm tra virtualenv, `requirements.txt` và biến môi trường `FLASK_APP`.
