# 🎨 HƯỚNG DẪN SỬ DỤNG UI MỚI

## Tổng Quan

Dự án đã được thiết kế lại UI hoàn toàn dựa trên các template có sẵn trong thư mục `thiet_ke/`. UI mới sử dụng:

- **Tailwind CSS** - Framework CSS utility-first
- **Material Symbols** - Icon set từ Google
- **Dark Theme** - Giao diện tối hiện đại
- **Responsive Design** - Tương thích mọi thiết bị

## 📁 Cấu Trúc Template Mới

```
templates/
├── base_layout.html          # ⭐ Layout chính (sidebar + main)
├── accounts_new.html          # Quản lý tài khoản (MỚI)
├── transactions_new.html      # Lịch sử giao dịch (MỚI)
├── loans_new.html             # Quản lý khoản nợ (MỚI)
├── dashboard_new.html         # Tổng quan (MỚI)
├── reports_new.html           # Báo cáo (MỚI)
│
├── accounts.html              # Template cũ (giữ lại để backup)
├── transactions.html          # Template cũ
├── loans.html                 # Template cũ
└── ...
```

## 🎨 Thiết Kế UI

### 1. Layout Chính (`base_layout.html`)

**Đặc điểm:**
- Sidebar bên trái màu xanh đen (#1c2620)
- Navigation với icons Material Symbols
- Flash messages với màu sắc tùy thuộc loại (success/error)
- Responsive và modern

**Các trang kế thừa từ layout này:**
```html
{% extends "base_layout.html" %}
{% block content %}
  <!-- Nội dung trang -->
{% endblock %}
```

### 2. Quản Lý Tài Khoản (`accounts_new.html`)

**Đặc điểm:**
- Card tổng số dư nổi bật
- Danh sách tài khoản dạng card
- Icons động tùy theo loại tài khoản (bank, cash, ewallet)
- Empty state khi chưa có tài khoản
- Nút actions (Edit, Delete) inline

**Màu sắc:**
- Background card: `#1c2620`
- Primary color: `#1dc962` (xanh lá)
- Text muted: `#9eb7a8`

### 3. Lịch Sử Giao Dịch (`transactions_new.html`)

**Đặc điểm:**
- Bộ lọc mạnh mẽ (search, account, category, type)
- Table view với pagination
- Icons category cho mỗi giao dịch
- Màu khác biệt cho thu nhập (xanh) và chi tiêu (đỏ)
- Empty state khi không có giao dịch

**Bộ lọc:**
- Search box với icon search
- Dropdown selects cho account, category, type
- Nút "Lọc" và "Xóa bộ lọc"

### 4. Quản Lý Khoản Nợ (`loans_new.html`)

**Đặc điểm:**
- Tab switching (Khoản vay / Khoản cho vay)
- Summary cards (Tổng nợ phải trả, Tổng nợ phải thu, Chênh lệch)
- Table với status badges (Đang nợ, Đã trả, Quá hạn)
- Màu sắc status:
  - Đang nợ: Yellow
  - Đã trả: Green  
  - Quá hạn: Red

### 5. Dashboard (`dashboard_new.html`)

**Đặc điểm:**
- 3 summary cards (Tổng số dư, Thu nhập, Chi tiêu)
- Biểu đồ thu chi (Bar chart hoặc Line chart)
- Biểu đồ tròn chi tiêu theo danh mục (Pie chart)
- Giao dịch gần đây (Recent transactions)

### 6. Báo Cáo (`reports_new.html`)

**Đặc điểm:**
- Filter theo thời gian (Ngày, Tuần, Tháng, Năm)
- Biểu đồ thu nhập vs chi tiêu theo thời gian
- Phân loại chi tiêu pie chart
- Table khoản vay và cho vay

## 🔧 Cách Sử Dụng

### Bước 1: Cập Nhật Controllers

Trong các controllers, thay đổi tên template:

```python
# CŨ
return render_template('accounts.html', ...)

# MỚI
return render_template('accounts_new.html', ...)
```

**Ví dụ cụ thể:**

```python
# features/accounts/controllers.py
class TaiKhoanController(BaseController):
    def index(self):
        accounts = TaiKhoanService.get_all()
        total_balance = sum(acc.balance for acc in accounts)
        return render_template('accounts_new.html',  # ← Đổi tên template
                             accounts=accounts,
                             total_balance=total_balance)
```

### Bước 2: Cập Nhật All Controllers

Cần cập nhật trong các file:
- `features/accounts/controllers.py` → `accounts_new.html`
- `features/transactions/controllers.py` → `transactions_new.html`  
- `features/loans/controllers.py` → `loans_new.html`
- `features/dashboard/controllers.py` → `dashboard_new.html`

### Bước 3: Test UI

```bash
python app.py
```

Truy cập:
- http://127.0.0.1:5000/accounts
- http://127.0.0.1:5000/transactions
- http://127.0.0.1:5000/loans
- http://127.0.0.1:5000/

## 🎯 Các Component UI Chính

### 1. Buttons

```html
<!-- Primary Button -->
<button class="flex ... bg-primary text-background-dark ...">
    <span class="material-symbols-outlined">add</span>
    <span>Thêm mới</span>
</button>

<!-- Secondary Button -->
<button class="flex ... bg-[#29382f] text-white ...">
    Chỉnh sửa
</button>

<!-- Danger Button -->
<button class="text-red-500 hover:bg-red-500/10 ...">
    <span class="material-symbols-outlined">delete</span>
</button>
```

### 2. Cards

```html
<div class="bg-[#1c2620] p-6 rounded-xl">
    <h3 class="text-white text-lg font-bold">Title</h3>
    <p class="text-[#9eb7a8]">Content</p>
</div>
```

### 3. Empty State

```html
<div class="text-center py-16 px-6 bg-[#1c2620] rounded-lg">
    <span class="material-symbols-outlined text-5xl text-[#9eb7a8]">icon</span>
    <h3 class="text-xl font-bold text-white mt-4">Tiêu đề</h3>
    <p class="text-[#9eb7a8] mt-2 mb-6">Mô tả</p>
    <button class="...">Action</button>
</div>
```

### 4. Table

```html
<div class="overflow-hidden rounded-xl border border-[#3d5245] bg-[#1c2620]">
    <table class="w-full text-sm text-left">
        <thead class="bg-[#29382f]">
            <tr>
                <th class="px-6 py-4 font-medium text-white">Header</th>
            </tr>
        </thead>
        <tbody class="divide-y divide-[#3d5245]">
            <tr>
                <td class="px-6 py-4 text-white">Data</td>
            </tr>
        </tbody>
    </table>
</div>
```

## 🌈 Color Palette

```css
Primary: #1dc962 (Xanh lá)
Background Dark: #111714
Card Background: #1c2620
Card Hover: #29382f
Text White: #ffffff
Text Muted: #9eb7a8
Border: #3d5245
Success/Income: #28a745 (Xanh)
Error/Expense: #dc3545 (Đỏ)
Warning: #ffc107 (Vàng)
```

## 📝 Icons Mapping

| Chức năng | Icon Material | Code |
|-----------|--------------|------|
| Dashboard | dashboard | `<span class="material-symbols-outlined">dashboard</span>` |
| Tài khoản | account_balance | `<span class="material-symbols-outlined">account_balance</span>` |
| Giao dịch | receipt_long | `<span class="material-symbols-outlined">receipt_long</span>` |
| Khoản nợ | credit_card | `<span class="material-symbols-outlined">credit_card</span>` |
| Báo cáo | assessment | `<span class="material-symbols-outlined">assessment</span>` |
| Thêm | add | `<span class="material-symbols-outlined">add</span>` |
| Sửa | edit | `<span class="material-symbols-outlined">edit</span>` |
| Xóa | delete | `<span class="material-symbols-outlined">delete</span>` |
| Tìm kiếm | search | `<span class="material-symbols-outlined">search</span>` |

## ✅ Checklist Chuyển Đổi UI

- [ ] Đổi tên template trong TaiKhoanController → `accounts_new.html`
- [ ] Đổi tên template trong GiaoDichController → `transactions_new.html`
- [ ] Đổi tên template trong KhoanNoController → `loans_new.html`
- [ ] Tạo `loans_new.html` (chưa có)
- [ ] Tạo `dashboard_new.html` (chưa có)
- [ ] Tạo `reports_new.html` (chưa có)
- [ ] Test tất cả các trang
- [ ] Xóa hoặc backup các template cũ

## 🚀 Next Steps

1. **Tạo các template còn thiếu:**
   - `loans_new.html`
   - `dashboard_new.html`
   - `reports_new.html`

2. **Tạo form templates:**
   - `add_account_new.html`
   - `edit_account_new.html`
   - `add_transaction_new.html`
   - `add_loan_new.html`

3. **Tích hợp Charts:**
   - Sử dụng Chart.js cho dashboard
   - Bar chart cho thu nhập vs chi tiêu
   - Pie chart cho phân loại chi tiêu

4. **Responsive Mobile:**
   - Test trên mobile
   - Sidebar collapse trên mobile
   - Table scrollable trên mobile

---

**🎉 Chúc bạn thành công với UI mới!**
