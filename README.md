# Finance Management Dashboard

## 📋 Tổng quan Project

Ứng dụng quản lý tài chính cá nhân được xây dựng bằng Flask, SQLAlchemy và Chart.js. Hệ thống cho phép người dùng quản lý tài khoản, giao dịch, khoản vay và tạo báo cáo tài chính.

## 🏗️ Kiến trúc hệ thống

### Backend (Flask)
- **app.py**: Entry point chính của ứng dụng
- **models.py**: Định nghĩa database models (Account, Transaction, Category, Loan)
- **views.py**: Tất cả routes và business logic
- **seed_data.py**: Dữ liệu mẫu để test

### Frontend
- **Templates**: Jinja2 templates cho giao diện
- **Static**: CSS và JavaScript cho styling và charts
- **Layout**: Responsive design với sidebar navigation

### Database
- **SQLite**: Database chính
- **SQLAlchemy ORM**: Quản lý database operations

## 📊 Chức năng đã implement

### 1. Account Management ✅
- **CRUD Operations**: Tạo, sửa, xóa tài khoản
- **Account Types**: Bank, Credit, Cash, E-Wallet, Investment, Savings
- **Internal Transfers**: Chuyển tiền giữa các tài khoản
- **Balance Tracking**: Theo dõi số dư real-time

### 2. Transaction Management ✅
- **CRUD Operations**: Quản lý giao dịch thu/chi
- **Categorization**: Phân loại theo danh mục
- **Filtering**: Lọc theo tài khoản, danh mục, loại
- **Pagination**: Phân trang cho danh sách giao dịch
- **Balance Updates**: Tự động cập nhật số dư tài khoản

### 3. Loan & Debt Management ✅
- **Loan Tracking**: Theo dõi khoản vay (mình vay người khác)
- **Lending Tracking**: Theo dõi khoản cho vay (mình cho người khác vay)
- **Interest Calculation**: Tính lãi suất
- **Status Management**: Active, Paid, Overdue
- **Due Date Tracking**: Theo dõi ngày đáo hạn

### 4. Reports & Analytics ✅
- **Monthly Summary**: Tổng kết thu chi hàng tháng
- **Category Analysis**: Phân tích chi tiêu theo danh mục
- **Account Overview**: Tổng quan tài khoản
- **Outstanding Loans**: Khoản vay chưa thanh toán
- **Charts**: Biểu đồ thu chi và phân loại chi tiêu

## 🗂️ Cấu trúc thư mục

```
finance_dashboard/
├── app.py                    # Flask entry point
├── models.py                 # Database models
├── views.py                  # Routes và business logic
├── seed_data.py             # Dữ liệu mẫu
├── requirements.txt         # Dependencies
├── database.db              # SQLite database
├── templates/               # Jinja2 templates
│   ├── layout.html          # Base template
│   ├── dashboard.html       # Trang chủ
│   ├── accounts.html        # Quản lý tài khoản
│   ├── add_account.html     # Thêm tài khoản
│   ├── edit_account.html    # Sửa tài khoản
│   ├── transfer_money.html  # Chuyển tiền
│   ├── transactions.html    # Lịch sử giao dịch
│   ├── add_transaction.html # Thêm giao dịch
│   ├── edit_transaction.html# Sửa giao dịch
│   ├── loans.html          # Quản lý khoản vay
│   ├── add_loan.html       # Thêm khoản vay
│   ├── edit_loan.html      # Sửa khoản vay
│   └── reports.html        # Báo cáo tài chính
└── static/                 # Static files
    ├── css/
    │   └── style.css       # Styling
    └── js/
        └── charts.js       # Chart.js implementation
```

## 🚀 Cách chạy project

### 1. Setup Environment
```bash
# Kích hoạt virtual environment
venv\Scripts\activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### 2. Chạy ứng dụng
```bash
python app.py
```

### 3. Truy cập ứng dụng
- URL: http://127.0.0.1:5000
- Database sẽ tự động tạo và seed dữ liệu mẫu

## 📋 Database Schema

### Account Table
- `id`: Primary key
- `name`: Tên tài khoản
- `type`: Loại tài khoản (Bank, Credit, Cash, etc.)
- `balance`: Số dư hiện tại

### Transaction Table
- `id`: Primary key
- `type`: Income hoặc Expense
- `amount`: Số tiền
- `date`: Ngày giao dịch
- `description`: Mô tả
- `account_id`: Foreign key to Account
- `category_id`: Foreign key to Category

### Category Table
- `id`: Primary key
- `name`: Tên danh mục
- `type`: Income hoặc Expense

### Loan Table
- `id`: Primary key
- `type`: Loan (vay) hoặc Lending (cho vay)
- `person_name`: Tên người vay/cho vay
- `principal_amount`: Số tiền gốc
- `interest_rate`: Lãi suất (%/năm)
- `loan_date`: Ngày vay
- `due_date`: Ngày đáo hạn
- `status`: Active, Paid, Overdue

## 🔧 Routes đã implement

### Account Management
- `GET /accounts` - Danh sách tài khoản
- `GET/POST /accounts/add` - Thêm tài khoản
- `GET/POST /accounts/<id>/edit` - Sửa tài khoản
- `POST /accounts/<id>/delete` - Xóa tài khoản
- `GET/POST /accounts/transfer` - Chuyển tiền

### Transaction Management
- `GET /transactions` - Danh sách giao dịch
- `GET/POST /transactions/add` - Thêm giao dịch
- `GET/POST /transactions/<id>/edit` - Sửa giao dịch
- `POST /transactions/<id>/delete` - Xóa giao dịch

### Loan Management
- `GET /loans` - Danh sách khoản vay
- `GET/POST /loans/add` - Thêm khoản vay
- `GET/POST /loans/<id>/edit` - Sửa khoản vay
- `POST /loans/<id>/delete` - Xóa khoản vay

### Reports
- `GET /reports` - Báo cáo tài chính
- `GET /` - Dashboard chính

## 🎨 Frontend Features

### Styling
- **Responsive Design**: Tương thích mobile
- **Modern UI**: Clean và professional
- **Color Scheme**: Teal (#00A88B) primary color
- **Flash Messages**: Thông báo success/error
- **Form Validation**: Client-side validation

### Charts
- **Chart.js**: Biểu đồ thu chi và phân loại
- **Real Data**: Sử dụng dữ liệu thật từ database
- **Error Handling**: Xử lý lỗi khi không có dữ liệu
- **Responsive**: Charts tự động resize

## 🔍 Code Quality

### Đã implement
- ✅ Input validation
- ✅ Error handling
- ✅ Flash messages
- ✅ Database transactions
- ✅ Responsive design
- ✅ Real-time balance updates

### Cần cải thiện
- ⚠️ Authentication/Authorization
- ⚠️ Input sanitization
- ⚠️ CSRF protection
- ⚠️ Rate limiting
- ⚠️ Logging system
- ⚠️ Unit tests

## 🚧 

### 1. Security
- User authentication (login/register)
- Password hashing
- Session management
- CSRF protection
- Input sanitization

### 2. Advanced Features
- Budget planning
- Recurring transactions
- Investment tracking
- Bill reminders
- Export to PDF/Excel
- Data backup/restore

### 3. API Development
- REST API endpoints
- API documentation
- API authentication
- Mobile app support

### 4. Performance
- Database indexing
- Caching
- Pagination optimization
- Query optimization

### 5. Testing
- Unit tests
- Integration tests
- End-to-end tests
- Performance tests

## 📝 Notes 

### 1. Database
- Database file: `database.db`
- Models đã được định nghĩa đầy đủ
- Relationships đã được setup
- Seed data có sẵn để test

### 2. Code Structure
- Tất cả routes trong `views.py`
- Business logic đã được implement
- Error handling cơ bản đã có
- Flash messages system hoạt động

### 3. Frontend
- Templates sử dụng Jinja2
- CSS đã được organize
- JavaScript cho charts
- Responsive design

### 4. Dependencies
- Flask: Web framework
- SQLAlchemy: ORM
- Chart.js: Charts (CDN)
- Jinja2: Template engine

## Todo

### Bước 1: Setup môi trường
```bash
cd finance_dashboard
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Bước 2: Test các tính năng
1. Truy cập http://127.0.0.1:5000
2. Test tạo tài khoản mới
3. Test thêm giao dịch
4. Test chuyển tiền
5. Test quản lý khoản vay
6. Xem báo cáo

### Bước 3: Phát triển tính năng mới
- Thêm authentication
- Implement budget planning
- Thêm recurring transactions
- Tạo API endpoints

### Bước 4: Cải thiện code quality
- Thêm unit tests
- Implement logging
- Add input validation
- Security improvements


---