# 📋 PHÂN CÔNG CÔNG VIỆC NHÓM 5 NGƯỜI

## 🏗️ Kiến Trúc Dự Án

Dự án sử dụng **kiến trúc phân tầng (Layered Architecture)** với **OOP** đầy đủ:

```
finance_dashboard/
├── features/                    # Các module chức năng
│   ├── base/                   # Base classes (Abstract)
│   │   ├── base_controller.py  # BaseController
│   │   └── base_service.py     # BaseService, BaseValidator
│   │
│   ├── dashboard/              # Feature 1: Dashboard & Reports
│   │   ├── controllers.py      # DashboardController, ReportController
│   │   ├── services.py         # DashboardService, ReportService
│   │   └── routes.py           # Blueprints
│   │
│   ├── accounts/               # Feature 2: Quản lý tài khoản
│   │   ├── controllers.py      # TaiKhoanController
│   │   ├── services.py         # TaiKhoanService, TaiKhoanValidator
│   │   └── routes.py           # Blueprint: /accounts
│   │
│   ├── transactions/           # Feature 3: Quản lý giao dịch
│   │   ├── controllers.py      # GiaoDichController
│   │   ├── services.py         # GiaoDichService, GiaoDichValidator
│   │   └── routes.py           # Blueprint: /transactions
│   │
│   └── loans/                  # Feature 4: Quản lý khoản nợ
│       ├── controllers.py      # KhoanNoController
│       ├── services.py         # KhoanNoService, ThanhToanKhoanNoService
│       └── routes.py           # Blueprint: /loans
│
├── models.py                   # Database models (chung)
├── app.py                      # Flask app entry point
├── seed_data.py                # Dữ liệu mẫu
└── templates/                  # HTML templates
```

---

## 👥 PHÂN CÔNG CHI TIẾT

### 🔵 THÀNH VIÊN 1: Dashboard & Reports
**Module**: `features/dashboard/`

**Trách nhiệm**:
- ✅ Trang chủ Dashboard (tổng quan tài chính)
- ✅ Biểu đồ thu chi 6 tháng (Line chart)
- ✅ Biểu đồ phân loại chi tiêu (Donut chart)
- ✅ Hiển thị giao dịch gần đây
- ✅ Trang Báo cáo tài chính (Reports)
- ✅ Tổng quan tài khoản và khoản nợ

**Files cần làm việc**:
```
features/dashboard/
├── controllers.py      # DashboardController, ReportController
├── services.py         # DashboardService, ReportService
└── routes.py           # dashboard_bp, reports_bp
```

**Routes**:
- `GET /` - Trang chủ dashboard
- `GET /reports` - Trang báo cáo

**Classes**:
- `DashboardController(BaseController)` - Xử lý trang dashboard
- `ReportController(BaseController)` - Xử lý trang reports
- `DashboardService(BaseService)` - Logic lấy dữ liệu tổng quan
- `ReportService(BaseService)` - Logic tạo báo cáo

**Tasks**:
1. Review và test các phương thức trong `DashboardService`
2. Kiểm tra biểu đồ Chart.js hiển thị đúng
3. Đảm bảo số liệu tổng hợp chính xác
4. Test responsive design

---

### 🟢 THÀNH VIÊN 2: Quản Lý Tài Khoản
**Module**: `features/accounts/`

**Trách nhiệm**:
- ✅ CRUD tài khoản (Tạo, Xem, Sửa, Xóa)
- ✅ Chuyển tiền giữa các tài khoản
- ✅ Tính tổng số dư
- ✅ Validate dữ liệu đầu vào
- ✅ Cập nhật số dư real-time

**Files cần làm việc**:
```
features/accounts/
├── controllers.py      # TaiKhoanController
├── services.py         # TaiKhoanService, TaiKhoanValidator
└── routes.py           # tai_khoan_bp
```

**Routes**:
- `GET /accounts` - Danh sách tài khoản
- `GET/POST /accounts/add` - Thêm tài khoản
- `GET/POST /accounts/<id>/edit` - Sửa tài khoản
- `POST /accounts/<id>/delete` - Xóa tài khoản
- `GET/POST /accounts/transfer` - Chuyển tiền

**Classes**:
- `TaiKhoanController(BaseController)`
- `TaiKhoanService(BaseService)`
- `TaiKhoanValidator(BaseValidator)`

**Tasks**:
1. Test CRUD operations
2. Test chuyển tiền với các trường hợp edge case
3. Validate: số dư không âm, tên không rỗng
4. Kiểm tra không xóa tài khoản có giao dịch
5. Test update số dư sau mỗi giao dịch

---

### 🟡 THÀNH VIÊN 3: Quản Lý Giao Dịch
**Module**: `features/transactions/`

**Trách nhiệm**:
- ✅ CRUD giao dịch (Tạo, Xem, Sửa, Xóa)
- ✅ Phân loại giao dịch (Income/Expense)
- ✅ Lọc giao dịch (theo tài khoản, danh mục, loại)
- ✅ Pagination
- ✅ Cập nhật số dư tài khoản tự động
- ✅ Quản lý danh mục (Category)

**Files cần làm việc**:
```
features/transactions/
├── controllers.py      # GiaoDichController
├── services.py         # GiaoDichService, DanhMucService, GiaoDichValidator
└── routes.py           # giao_dich_bp
```

**Routes**:
- `GET /transactions` - Danh sách giao dịch (có filter & pagination)
- `GET/POST /transactions/add` - Thêm giao dịch
- `GET/POST /transactions/<id>/edit` - Sửa giao dịch
- `POST /transactions/<id>/delete` - Xóa giao dịch

**Classes**:
- `GiaoDichController(BaseController)`
- `GiaoDichService(BaseService)`
- `DanhMucService(BaseService)`
- `GiaoDichValidator(BaseValidator)`

**Tasks**:
1. Test CRUD operations
2. Test filtering (account, category, type)
3. Test pagination
4. Validate: amount > 0, date không rỗng
5. Kiểm tra số dư tài khoản cập nhật đúng
6. Test hoàn tác giao dịch khi edit/delete

---

### 🔴 THÀNH VIÊN 4: Quản Lý Khoản Nợ
**Module**: `features/loans/`

**Trách nhiệm**:
- ✅ CRUD khoản vay/cho vay (Loan/Lending)
- ✅ Tính lãi suất
- ✅ Tính tổng tiền phải trả
- ✅ Tính số tiền còn nợ
- ✅ Thêm thanh toán (LoanPayment)
- ✅ Lịch sử thanh toán
- ✅ Cập nhật trạng thái (Active/Paid)

**Files cần làm việc**:
```
features/loans/
├── controllers.py      # KhoanNoController
├── services.py         # KhoanNoService, ThanhToanKhoanNoService, KhoanNoValidator
└── routes.py           # khoan_no_bp
```

**Routes**:
- `GET /loans` - Danh sách khoản vay/cho vay
- `GET/POST /loans/add` - Thêm khoản nợ
- `GET/POST /loans/<id>/edit` - Sửa khoản nợ
- `POST /loans/<id>/delete` - Xóa khoản nợ
- `GET /loans/<id>` - Chi tiết khoản nợ
- `POST /loans/<id>/payment` - Thêm thanh toán

**Classes**:
- `KhoanNoController(BaseController)`
- `KhoanNoService(BaseService)`
- `ThanhToanKhoanNoService(BaseService)`
- `KhoanNoValidator(BaseValidator)`

**Tasks**:
1. Test CRUD operations
2. Test tính lãi suất (công thức lãi đơn)
3. Test thêm thanh toán
4. Validate: số tiền thanh toán không vượt số nợ
5. Test cập nhật trạng thái tự động khi trả hết
6. Tạo template `loan_detail.html` để hiển thị chi tiết

---

### 🟣 THÀNH VIÊN 5: Testing & Integration
**Module**: Tất cả modules

**Trách nhiệm**:
- ✅ Viết Unit Tests cho tất cả Services
- ✅ Integration Testing
- ✅ Test các edge cases
- ✅ Kiểm tra consistency của database
- ✅ Review code của các thành viên khác
- ✅ Tạo documentation
- ✅ Fix bugs phát hiện trong quá trình test

**Files cần làm việc**:
```
tests/
├── test_accounts.py
├── test_transactions.py
├── test_loans.py
├── test_dashboard.py
└── test_integration.py
```

**Test Cases Quan Trọng**:
1. **Account Tests**:
   - Tạo tài khoản với balance âm → Fail
   - Xóa tài khoản có giao dịch → Fail
   - Chuyển tiền không đủ số dư → Fail

2. **Transaction Tests**:
   - Tạo giao dịch với amount <= 0 → Fail
   - Expense vượt số dư → Fail
   - Edit giao dịch → số dư cập nhật đúng

3. **Loan Tests**:
   - Tính lãi suất đúng công thức
   - Thanh toán vượt số nợ → Fail
   - Trả hết nợ → status = 'Paid'

4. **Integration Tests**:
   - Chuyển tiền → tạo 2 transactions → số dư 2 tài khoản đúng
   - Xóa giao dịch → hoàn tác số dư

**Tasks**:
1. Setup pytest
2. Viết test cases cho mỗi Service
3. Tạo fixtures và mock data
4. Run tests và báo cáo coverage
5. Review code và tạo Pull Requests

---

## 🔧 QUY TRÌNH LÀM VIỆC

### Bước 1: Setup môi trường
```bash
# Clone repo
git clone <repo-url>
cd finance_dashboard

# Tạo virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Cài đặt dependencies
pip install -r requirements.txt

# Chạy app
python app.py
```

### Bước 2: Làm việc trên feature của mình
```bash
# Tạo branch mới
git checkout -b feature/ten-chuc-nang

# Code và test
# ...

# Commit thường xuyên
git add .
git commit -m "feat: mô tả thay đổi"

# Push lên GitHub
git push origin feature/ten-chuc-nang

# Tạo Pull Request
```

### Bước 3: Code Review
- Mỗi PR cần ít nhất 1 người review
- Thành viên 5 (Testing) review tất cả PRs
- Fix các comments trước khi merge

### Bước 4: Testing
- Test local trước khi push
- Chạy full test suite trước khi merge
- Không merge code có tests fail

---

## 📚 TÀI LIỆU THAM KHẢO

### OOP Concepts Sử Dụng
1. **Inheritance (Kế thừa)**: Tất cả Controller kế thừa `BaseController`, Service kế thừa `BaseService`
2. **Abstraction (Trừu tượng)**: Base classes định nghĩa interface chung
3. **Encapsulation (Đóng gói)**: Business logic trong Services, UI logic trong Controllers
4. **Polymorphism (Đa hình)**: Các Service override các phương thức của BaseService

### Design Patterns
1. **MVC Pattern**: Models - Views (Templates) - Controllers
2. **Service Layer Pattern**: Business logic tách biệt khỏi Controllers
3. **Repository Pattern**: BaseService cung cấp CRUD operations
4. **Validator Pattern**: Validate dữ liệu trước khi xử lý

### Code Style
- Follow PEP 8
- Docstrings cho tất cả classes và methods
- Type hints khi có thể
- Comments giải thích logic phức tạp

---

## ✅ CHECKLIST HOÀN THÀNH

### Thành viên 1 (Dashboard)
- [ ] Dashboard hiển thị đúng số liệu
- [ ] Biểu đồ Line chart hoạt động
- [ ] Biểu đồ Donut chart hoạt động
- [ ] Reports hiển thị đầy đủ
- [ ] Code có docstrings và comments

### Thành viên 2 (Accounts)
- [ ] CRUD tài khoản hoạt động
- [ ] Chuyển tiền hoạt động
- [ ] Validation đầy đủ
- [ ] Edge cases được xử lý
- [ ] Code có docstrings và comments

### Thành viên 3 (Transactions)
- [ ] CRUD giao dịch hoạt động
- [ ] Filtering hoạt động
- [ ] Pagination hoạt động
- [ ] Số dư cập nhật đúng
- [ ] Code có docstrings và comments

### Thành viên 4 (Loans)
- [ ] CRUD khoản nợ hoạt động
- [ ] Tính lãi đúng
- [ ] Thanh toán hoạt động
- [ ] Lịch sử thanh toán hiển thị
- [ ] Code có docstrings và comments

### Thành viên 5 (Testing)
- [ ] Test coverage >= 80%
- [ ] Tất cả tests pass
- [ ] Documentation hoàn chỉnh
- [ ] Code review hoàn tất
- [ ] README cập nhật

---

## 📞 HỖ TRỢ

Nếu gặp vấn đề:
1. Check documentation trong code
2. Hỏi trong group chat
3. Tạo issue trên GitHub
4. Ask team lead

**Chúc các bạn code vui vẻ! 🚀**
