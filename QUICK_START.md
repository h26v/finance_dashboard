# 🚀 Quick Start Guide

## Đã sửa các lỗi:

### ✅ Lỗi 1: BuildError 'khoan_no.index'
- **Nguyên nhân**: Blueprint dùng tên tiếng Việt `khoan_no`
- **Giải pháp**: Đổi tất cả `khoan_no` → `loans`
- **Files đã sửa**:
  - `src/features/loans/routes.py` - Blueprint name
  - `src/features/loans/controllers.py` - Redirects
  - `src/features/loans/__init__.py` - Export name
  - `app.py` - Import statement
  - Tất cả templates (layout.html, loans.html, add_loan.html, edit_loan.html, loan_detail.html)

### ✅ Lỗi 2: SQLAlchemy Instance Not Registered
- **Nguyên nhân**: App đang init sai database instance
- **Giải pháp**: Đổi từ `src.infrastructure.persistence.sqlalchemy_models.db` → `src.models.db`
- **Files đã sửa**:
  - `app.py` - Import statement (dòng 8)

### ✅ Đã xóa files dư thừa:
- `templates/accounts_new.html`
- `templates/transactions_new.html`
- `templates/base_layout.html`

## 🎯 Khởi động server:

```bash
# Bước 1: Mở terminal mới (hoặc đóng terminal cũ)
cd c:\Users\HP\Pictures\finance_dashboard

# Bước 2: Khởi động server
python app.py

# Bước 3: Truy cập
# Dashboard: http://127.0.0.1:5000/
# Loans:     http://127.0.0.1:5000/loans/
```

## ✅ Xác nhận server hoạt động:

Khi server khởi động thành công, bạn sẽ thấy:

```
Blueprints registered:
  - Dashboard: /
  - Accounts: /accounts
  - Transactions: /transactions
  - Reports: /reports
  - Loans: /loans

🚀 Server starting on http://127.0.0.1:5000
```

## 📝 Lưu ý:

1. **PHẢI restart server** sau mỗi lần thay đổi code Python
2. **Nên đóng terminal cũ hoàn toàn** trước khi mở terminal mới
3. Nếu gặp lỗi cache, xóa tất cả `__pycache__` folders

## 🎊 Tất cả đã sẵn sàng!

Server đã được cấu hình đúng và sẵn sàng sử dụng!

