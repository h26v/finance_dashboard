"""
KhoanNo Routes - Định nghĩa các URL endpoints cho KhoanNo
"""
from flask import Blueprint
from .controllers import KhoanNoController

# Tạo Blueprint cho khoan_no
khoan_no_bp = Blueprint('khoan_no', __name__, url_prefix='/loans')

# Khởi tạo controller
controller = KhoanNoController()


# Routes cho KhoanNo Management
@khoan_no_bp.route('/')
def index():
    """GET /loans - Danh sách khoản vay/cho vay"""
    return controller.index()


@khoan_no_bp.route('/add', methods=['GET', 'POST'])
def create():
    """GET/POST /loans/add - Thêm khoản vay/cho vay mới"""
    return controller.create()


@khoan_no_bp.route('/<int:loan_id>/edit', methods=['GET', 'POST'])
def edit(loan_id):
    """GET/POST /loans/<id>/edit - Sửa khoản nợ"""
    return controller.edit(loan_id)


@khoan_no_bp.route('/<int:loan_id>/delete', methods=['POST'])
def delete(loan_id):
    """POST /loans/<id>/delete - Xóa khoản nợ"""
    return controller.delete(loan_id)


@khoan_no_bp.route('/<int:loan_id>')
def detail(loan_id):
    """GET /loans/<id> - Xem chi tiết khoản nợ"""
    return controller.detail(loan_id)


@khoan_no_bp.route('/<int:loan_id>/payment', methods=['POST'])
def add_payment(loan_id):
    """POST /loans/<id>/payment - Thêm thanh toán"""
    return controller.add_payment(loan_id)
