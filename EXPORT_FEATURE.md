# Chức năng Xuất Dữ Liệu (Export to Excel/CSV)

## Tổng quan
Chức năng xuất dữ liệu cho phép người dùng xuất các báo cáo về giao dịch, tài khoản, và khoản nợ ra file Excel hoặc CSV để phân tích offline.

## Tính năng

### 1. Xuất Giao Dịch
- **Excel**: Xuất danh sách giao dịch với format đẹp, có màu sắc, border và tổng kết
  - URL: `/reports/export/transactions/excel`
  - Hỗ trợ lọc theo ngày (start_date, end_date)
  - Tự động tính tổng thu nhập, chi tiêu, chênh lệch
  - Format số tiền chuẩn

- **CSV**: Xuất giao dịch ra file CSV đơn giản
  - URL: `/reports/export/transactions/csv`
  - Encoding UTF-8 BOM để tương thích Excel
  - Hỗ trợ lọc theo ngày

### 2. Xuất Tài Khoản
- **Excel**: Xuất danh sách tài khoản
  - URL: `/reports/export/accounts/excel`
  - Hiển thị ID, tên, loại, số dư
  - Format đẹp với header màu xanh

### 3. Xuất Khoản Nợ
- **Excel**: Xuất danh sách khoản vay/cho vay
  - URL: `/reports/export/loans/excel`
  - Hiển thị đầy đủ thông tin: loại, người vay/cho vay, số tiền, lãi suất, ngày, trạng thái

## Kiến trúc

### Clean Architecture
```
src/features/reports/
├── __init__.py              # Package initialization
├── services.py              # Business logic (Service Layer)
├── controllers.py           # HTTP handling (Controller Layer)
└── routes.py                # Route definitions
```

### Export Service (`services.py`)
- `ExportService`: Service xử lý logic xuất dữ liệu
  - `export_transactions_to_excel()`: Xuất giao dịch ra Excel
  - `export_transactions_to_csv()`: Xuất giao dịch ra CSV
  - `export_accounts_to_excel()`: Xuất tài khoản ra Excel
  - `export_loans_to_excel()`: Xuất khoản nợ ra Excel

### Export Controller (`controllers.py`)
- `ExportController`: Controller xử lý HTTP requests
  - `export_transactions_excel()`: Endpoint xuất giao dịch Excel
  - `export_transactions_csv()`: Endpoint xuất giao dịch CSV
  - `export_accounts_excel()`: Endpoint xuất tài khoản Excel
  - `export_loans_excel()`: Endpoint xuất khoản nợ Excel

### Routes (`routes.py` hoặc `src/presentation/web/routes/report_routes.py`)
```python
@reports_bp.route('/export/transactions/excel')
@reports_bp.route('/export/transactions/csv')
@reports_bp.route('/export/accounts/excel')
@reports_bp.route('/export/loans/excel')
```

## Cách sử dụng

### 1. Trong giao diện web

#### Trang Giao Dịch (`/transactions`)
- Click nút **"Xuất Excel"** hoặc **"Xuất CSV"**
- File sẽ tự động tải về với tên: `GiaoDich_YYYYMMDD_HHMMSS.xlsx` hoặc `.csv`
- Nếu có filter (ngày, tài khoản, danh mục), file xuất sẽ theo filter đó

#### Trang Tài Khoản (`/accounts`)
- Click nút **"Xuất Excel"**
- File: `TaiKhoan_YYYYMMDD_HHMMSS.xlsx`

#### Trang Khoản Nợ (`/loans`)
- Click nút **"Xuất Excel"**
- File: `KhoanNo_YYYYMMDD_HHMMSS.xlsx`

### 2. Qua API (có thể test bằng curl)

```bash
# Xuất tất cả giao dịch ra Excel
curl http://localhost:5000/reports/export/transactions/excel -o transactions.xlsx

# Xuất giao dịch có filter ngày
curl "http://localhost:5000/reports/export/transactions/excel?start_date=2024-01-01&end_date=2024-12-31" -o transactions_2024.xlsx

# Xuất CSV
curl http://localhost:5000/reports/export/transactions/csv -o transactions.csv

# Xuất tài khoản
curl http://localhost:5000/reports/export/accounts/excel -o accounts.xlsx

# Xuất khoản nợ
curl http://localhost:5000/reports/export/loans/excel -o loans.xlsx
```

## Thư viện sử dụng

### openpyxl (3.1.2)
- Tạo và chỉnh sửa file Excel (.xlsx)
- Styling: màu sắc, font, border, alignment
- Format số: `#,##0` cho số tiền

### pandas (2.0.3)
- Xử lý data dưới dạng DataFrame
- Export CSV với encoding UTF-8 BOM
- Tích hợp với openpyxl để export Excel

## Format File Excel

### Giao Dịch Excel
```
┌────┬───────────┬──────────┬───────────┬────────────┬──────────┬──────────┐
│ ID │   Ngày    │   Loại   │ Số tiền   │   Mô tả    │ Tài khoản│ Danh mục │
├────┼───────────┼──────────┼───────────┼────────────┼──────────┼──────────┤
│ 1  │ 15/10/2024│ Thu nhập │ 5,000,000 │ Lương      │ Ngân hàng│ Lương    │
│ 2  │ 16/10/2024│ Chi tiêu │ 500,000   │ Mua sắm    │ Ví       │ Ăn uống  │
└────┴───────────┴──────────┴───────────┴────────────┴──────────┴──────────┘

                   Tổng thu nhập:    5,000,000
                   Tổng chi tiêu:      500,000
                   Chênh lệch:       4,500,000
```

**Features:**
- Header màu xanh (#1DC962) với chữ trắng
- Border cho tất cả cells
- Số tiền align phải và format `#,##0`
- Auto-adjust column width
- Tổng kết tự động với font đậm
- Chênh lệch có màu: xanh nếu dương, đỏ nếu âm

## Error Handling

### Service Layer
- Xử lý query database
- Validate data trước khi export
- Return BytesIO object hoặc String

### Controller Layer
- Try-catch để bắt lỗi
- Flash error message nếu có lỗi
- Redirect về trang tương ứng nếu lỗi

### Ví dụ lỗi
```python
try:
    excel_file = ExportService.export_transactions_to_excel(start_date, end_date)
    return send_file(excel_file, ...)
except Exception as e:
    self.flash_error(f'Lỗi xuất file: {str(e)}')
    return self.redirect_to('transactions.index')
```

## Testing

### Kiểm tra import
```bash
python test_export.py
```

### Kiểm tra chức năng
1. Start ứng dụng: `python app.py`
2. Truy cập: `http://localhost:5000/transactions`
3. Click nút "Xuất Excel" hoặc "Xuất CSV"
4. Kiểm tra file tải về

## Cải tiến trong tương lai

### Tính năng bổ sung
- [ ] Xuất báo cáo tổng hợp theo tháng/năm
- [ ] Xuất biểu đồ vào Excel (openpyxl.chart)
- [ ] Email file export tự động
- [ ] Schedule export định kỳ
- [ ] Export PDF (reportlab)
- [ ] Template tùy chỉnh

### Tối ưu
- [ ] Cache query results
- [ ] Pagination cho export lớn
- [ ] Background job cho file lớn (Celery)
- [ ] Compress file trước khi download

## Troubleshooting

### Lỗi: Module not found
```bash
pip install openpyxl pandas
```

### Lỗi: File không tải về
- Kiểm tra browser settings
- Kiểm tra disk space
- Xem console log lỗi

### File Excel lỗi font tiếng Việt
- File đã dùng UTF-8
- Nếu vẫn lỗi, mở Excel > Options > Advanced > Enable UTF-8

### CSV không hiển thị đúng trong Excel
- File đã dùng UTF-8 BOM
- Import CSV thay vì double-click: Data > From Text/CSV

## License
MIT
