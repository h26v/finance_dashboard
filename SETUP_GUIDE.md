# 🚀 HƯỚNG DẪN CHẠY DỰ ÁN

## Kiến Trúc Mới

Dự án đã được tái cấu trúc hoàn toàn theo **OOP và phân tầng (Layered Architecture)**:

```
finance_dashboard/
├── features/                    # ⭐ FEATURES (Modules chức năng)
│   ├── base/                   # Base classes (Abstract)
│   │   ├── base_controller.py
│   │   └── base_service.py
│   │
│   ├── dashboard/              # Dashboard & Reports
│   ├── accounts/               # Quản lý tài khoản
│   ├── transactions/           # Quản lý giao dịch
│   └── loans/                  # Quản lý khoản nợ
│
├── models.py                   # Database Models
├── app.py                      # ⭐ Flask App (đã cập nhật)
├── seed_data.py
├── templates/                  # HTML templates (giữ nguyên)
└── static/                     # CSS & JS (giữ nguyên)
```

## ⚠️ THAY ĐỔI QUAN TRỌNG

### 1. File `app.py` đã được cập nhật
- **XÓA** import `from views import main_bp`
- **THÊM** imports từ các features:
  ```python
  from features.dashboard.routes import dashboard_bp, reports_bp
  from features.accounts import tai_khoan_bp
  from features.transactions import giao_dich_bp
  from features.loans import khoan_no_bp
  ```

### 2. File `views.py` CŨ - KHÔNG CÒN SỬ DỤNG
- Logic đã được tách vào các modules trong `features/`
- Bạn có thể xóa hoặc giữ lại để tham khảo

### 3. Routes Mapping
| Cũ | Mới | Module |
|---|---|---|
| `/` | `/` | `features/dashboard/` |
| `/accounts` | `/accounts` | `features/accounts/` |
| `/transactions` | `/transactions` | `features/transactions/` |
| `/loans` | `/loans` | `features/loans/` |
| `/reports` | `/reports` | `features/dashboard/` |

## 🏃 Chạy Dự Án

### Bước 1: Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### Bước 2: Chạy app
```bash
python app.py
```

### Bước 3: Truy cập
```
http://127.0.0.1:5000
```

## 🎯 Kiểm Tra Các Chức Năng

### ✅ Dashboard (Trang chủ)
- URL: `http://127.0.0.1:5000/`
- Hiển thị: Tổng quan, biểu đồ, giao dịch gần đây

### ✅ Quản lý tài khoản
- URL: `http://127.0.0.1:5000/accounts`
- CRUD: Tạo, Sửa, Xóa tài khoản
- Chuyển tiền: `http://127.0.0.1:5000/accounts/transfer`

### ✅ Quản lý giao dịch
- URL: `http://127.0.0.1:5000/transactions`
- CRUD: Tạo, Sửa, Xóa giao dịch
- Filtering: theo tài khoản, danh mục, loại

### ✅ Quản lý khoản nợ
- URL: `http://127.0.0.1:5000/loans`
- CRUD: Tạo, Sửa, Xóa khoản vay/cho vay
- Chi tiết: `http://127.0.0.1:5000/loans/<id>`

### ✅ Báo cáo
- URL: `http://127.0.0.1:5000/reports`
- Hiển thị: Báo cáo tháng, tổng quan tài khoản, khoản nợ

## 🐛 Troubleshooting

### Lỗi: ModuleNotFoundError: No module named 'views'
**Nguyên nhân**: `app.py` cũ vẫn import `views.py`  
**Giải pháp**: Đã cập nhật `app.py` - chạy lại `python app.py`

### Lỗi: ImportError: cannot import name 'tai_khoan_bp'
**Nguyên nhân**: Features chưa được tạo đầy đủ  
**Giải pháp**: Đảm bảo tất cả files trong `features/` đã được tạo

### Lỗi: Template not found
**Nguyên nhân**: Templates HTML chưa được tạo hoặc đường dẫn sai  
**Giải pháp**: Đảm bảo tất cả templates trong `templates/` tồn tại

## 📝 Phân Công Nhóm

Xem chi tiết trong file: **`TEAM_ASSIGNMENT.md`**

- **Thành viên 1**: Dashboard & Reports
- **Thành viên 2**: Quản lý tài khoản
- **Thành viên 3**: Quản lý giao dịch
- **Thành viên 4**: Quản lý khoản nợ
- **Thành viên 5**: Testing & Integration

## 🔥 Điểm Nổi Bật

### 1. OOP Đầy Đủ
- **Inheritance**: Tất cả Controller/Service kế thừa Base classes
- **Abstraction**: Base classes định nghĩa interface chung
- **Encapsulation**: Business logic trong Services
- **Polymorphism**: Override methods từ Base classes

### 2. Design Patterns
- **MVC Pattern**: Models - Views - Controllers
- **Service Layer Pattern**: Tách business logic
- **Repository Pattern**: CRUD operations trong BaseService
- **Validator Pattern**: Validate dữ liệu trước xử lý

### 3. Dễ Mở Rộng
- Thêm feature mới: Tạo folder mới trong `features/`
- Kế thừa Base classes
- Register blueprint trong `app.py`

### 4. Dễ Phân Công
- Mỗi feature = 1 folder riêng
- Không ảnh hưởng lẫn nhau
- Merge code dễ dàng

## 📚 Tài Liệu Tham Khảo

### Code Structure
```python
# Controller Example
class TaiKhoanController(BaseController):
    def index(self):
        # Xử lý HTTP request
        accounts = TaiKhoanService.get_all()
        return render_template('accounts.html', accounts=accounts)

# Service Example
class TaiKhoanService(BaseService):
    model = Account
    
    @classmethod
    def create_account(cls, name, type, balance):
        # Business logic
        account = Account(name=name, type=type, balance=balance)
        db.session.add(account)
        db.session.commit()
        return account

# Validator Example
class TaiKhoanValidator(BaseValidator):
    @staticmethod
    def validate(name, type, balance):
        errors = []
        if not name:
            errors.append('Tên không được rỗng')
        return errors
```

### Routes Example
```python
from flask import Blueprint
from .controllers import TaiKhoanController

tai_khoan_bp = Blueprint('tai_khoan', __name__, url_prefix='/accounts')
controller = TaiKhoanController()

@tai_khoan_bp.route('/')
def index():
    return controller.index()
```

## ✨ Next Steps

1. **Test tất cả chức năng**
2. **Tạo template HTML thiếu** (nếu có)
3. **Viết Unit Tests**
4. **Tạo documentation chi tiết hơn**
5. **Thêm authentication** (optional)

---

**Good luck! 🎉**
