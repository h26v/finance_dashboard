from flask import Flask
from models import db
import os


def create_app():
    app = Flask(__name__)
    
    # Cấu hình Flask
    app.secret_key = 'your-secret-key-change-this-in-production'
    
    # Cấu hình database SQLite
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Khởi tạo database với app
    db.init_app(app)

    # Đăng ký tất cả Blueprints từ các features
    from features.dashboard.routes import dashboard_bp, reports_bp
    from features.accounts import tai_khoan_bp
    from features.transactions import giao_dich_bp
    from features.loans import khoan_no_bp
    
    app.register_blueprint(dashboard_bp)  # Route: /
    app.register_blueprint(reports_bp)  # Route: /reports
    app.register_blueprint(tai_khoan_bp)  # Route: /accounts
    app.register_blueprint(giao_dich_bp)  # Route: /transactions
    app.register_blueprint(khoan_no_bp)  # Route: /loans

    with app.app_context():
        # Tạo tất cả các bảng nếu chúng chưa tồn tại
        db.create_all()
        # Hàm để thêm dữ liệu mẫu
        from seed_data import seed_data
        seed_data()
        
    return app


if __name__ == '__main__':
    app = create_app()
    # Disable reloader on Windows to avoid socket.fromfd errors
    app.run(debug=True, use_reloader=False)