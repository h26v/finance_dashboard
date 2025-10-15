from flask import Flask
from models import db
from views import main_bp
import os

def create_app():
    app = Flask(__name__)
    
    # Cấu hình database SQLite
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Khởi tạo database với app
    db.init_app(app)

    # Đăng ký Blueprint
    app.register_blueprint(main_bp)

    with app.app_context():
        # Tạo tất cả các bảng nếu chúng chưa tồn tại
        db.create_all()
        # Hàm để thêm dữ liệu mẫu
        from seed_data import seed_data
        seed_data()
        
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)