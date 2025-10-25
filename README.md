# Finance Dashboard
![GitHub Copilot](https://img.shields.io/badge/GitHub_Copilot-8957E5?style=for-the-badge&logo=github-copilot&logoColor=white)
![Google Gemini](https://img.shields.io/badge/google%20gemini-8E75B2?style=for-the-badge&logo=google%20gemini&logoColor=white)
![ChatGPT](https://img.shields.io/badge/chatGPT-74aa9c?style=for-the-badge&logo=openai&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

Ứng dụng quản lý tài chính cá nhân với kiến trúc Clean Architecture + DDD, hỗ trợ quản lý tài khoản, giao dịch, khoản vay và báo cáo.

- Live demo: https://kaitovu.site
- Default credential: `admin@example.com` / `admin123`

## Tính năng chính

- Tổng quan Dashboard (số dư, thu/chi, thống kê nhanh)
- Quản lý tài khoản (ngân hàng, tiền mặt…)
- Ghi nhận giao dịch (thu/chi, phân loại danh mục)
- Quản lý khoản vay và lịch thanh toán
- Báo cáo và lọc theo danh mục/thời gian
- Xác thực cơ bản (đăng nhập/đăng ký)

## Công nghệ

- Backend: Flask 2.3, Flask-SQLAlchemy 3.x
- View: Jinja2, HTML/CSS/JS
- CSDL mặc định: SQLite (có thể đổi sang Postgres/MySQL qua biến môi trường)

## Cấu trúc dự án (rút gọn)

```
app.py                 # Application Factory + entry point dev
config.py              # Cấu hình môi trường
requirements.txt       # Thư viện Python
src/
  domain/              # Domain model, services, repositories (DDD)
  features/            # Tổ chức theo tính năng (accounts, loans, ...)
  infrastructure/      # DI container, mappers, persistence
  presentation/web/    # Routes/Controllers cho giao diện web
static/                # CSS/JS tĩnh
templates/             # Giao diện Jinja2
```

## Biến môi trường

- `SECRET_KEY`: Khóa bí mật Flask
- `DATABASE_URL`: Chuỗi kết nối SQLAlchemy. Ví dụ:
  - SQLite (file tuyệt đối): `sqlite:////opt/finance_dashboard/data/app.db`
  - Postgres: `postgresql+psycopg2://user:pass@host:5432/dbname`
  - MySQL: `mysql+pymysql://user:pass@host:3306/dbname`
- `LOAN_REMINDER_DAYS`: Số ngày nhắc trước hạn trả khoản vay (mặc định: 7)

Mặc định nếu không đặt `DATABASE_URL`, ứng dụng dùng SQLite file `database.db` trong thư mục dự án.

---

## Chạy ở môi trường Development

Yêu cầu: Python 3.9+.

```powershell
# 1) Tạo và kích hoạt virtualenv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) Cài dependencies
pip install -r requirements.txt

# 3) Chạy ứng dụng (dev)
python .\app.py
```


Đăng nhập: `http://localhost/` 

- Email: `admin@example.com`
- Mật khẩu: `admin123`

---

## Triển khai Production trên Ubuntu (Gunicorn + Nginx)

Các bước dưới đây minh họa triển khai tại thư mục `/opt/finance_dashboard`, reverse proxy qua Nginx, và chạy Gunicorn bằng systemd.

#### 1) Cài đặt hệ thống

```bash
sudo apt update && sudo apt install -y python3-pip python3-venv nginx git
```

#### 2) Lấy mã nguồn và cài dependencies

```bash
sudo mkdir -p /opt/finance_dashboard
sudo chown $USER:$USER /opt/finance_dashboard
cd /opt/finance_dashboard

git clone https://github.com/kaito7926/finance_dashboard.git .
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3) Tạo systemd service cho Gunicorn

Tạo file dịch vụ: `/etc/systemd/system/finance-dashboard.service`

```ini
[Unit]
Description=Finance Dashboard (Gunicorn)
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/finance_dashboard
Environment=SECRET_KEY=change-me-strong
# Ví dụ SQLite file riêng trong /opt/finance_dashboard/data
Environment=DATABASE_URL=sqlite:////opt/finance_dashboard/data/app.db

ExecStart=/opt/finance_dashboard/venv/bin/gunicorn -w 3 -b 127.0.0.1:8000 "app:create_app('production')"
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Kích hoạt và chạy dịch vụ:

```bash
sudo mkdir -p /opt/finance_dashboard/data
sudo chown -R www-data:www-data /opt/finance_dashboard
sudo systemctl daemon-reload
sudo systemctl enable --now finance-dashboard
sudo systemctl status finance-dashboard --no-pager
```

#### 4) Cấu hình Nginx (reverse proxy + static)

Tạo file cấu hình: `/etc/nginx/sites-available/finance-dashboard`

```nginx
server {
    listen 80;
    server_name kaitovu.site;  # Đổi thành domain của bạn

    # Tối ưu proxy tới Gunicorn
    location /static/ {
        alias /opt/finance_dashboard/static/;
        access_log off;
        expires 30d;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300;
    }
}
```

Kích hoạt site và reload Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/finance-dashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

(Tùy chọn) Bật HTTPS với Let’s Encrypt:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d kaitovu.site
```

#### 5) Kiểm tra và cập nhật

- Kiểm tra service: `sudo systemctl status finance-dashboard`
- Log ứng dụng: `journalctl -u finance-dashboard -f`
- Cập nhật phiên bản mới:
  ```bash
  cd /opt/finance_dashboard
  sudo -u www-data git pull
  sudo systemctl restart finance-dashboard
  ```

---




