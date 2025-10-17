"""
TaiKhoan Routes - Định nghĩa các URL endpoints cho TaiKhoan
"""
from flask import Blueprint
from .controllers import TaiKhoanController

# Tạo Blueprint cho tai_khoan
tai_khoan_bp = Blueprint('tai_khoan', __name__, url_prefix='/accounts')

# Khởi tạo controller
controller = TaiKhoanController()


# Routes cho TaiKhoan Management
@tai_khoan_bp.route('/')
def index():
    """GET /accounts - Danh sách tài khoản"""
    return controller.index()


@tai_khoan_bp.route('/add', methods=['GET', 'POST'])
def create():
    """GET/POST /accounts/add - Thêm tài khoản mới"""
    return controller.create()


@tai_khoan_bp.route('/<int:account_id>/edit', methods=['GET', 'POST'])
def edit(account_id):
    """GET/POST /accounts/<id>/edit - Sửa tài khoản"""
    return controller.edit(account_id)


@tai_khoan_bp.route('/<int:account_id>/delete', methods=['POST'])
def delete(account_id):
    """POST /accounts/<id>/delete - Xóa tài khoản"""
    return controller.delete(account_id)


@tai_khoan_bp.route('/transfer', methods=['GET', 'POST'])
def transfer():
    """GET/POST /accounts/transfer - Chuyển tiền"""
    return controller.transfer()
