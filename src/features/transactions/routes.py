"""
GiaoDich Routes - Định nghĩa các URL endpoints cho GiaoDich
"""
from flask import Blueprint
from .controllers import GiaoDichController

# Tạo Blueprint cho giao_dich
giao_dich_bp = Blueprint('giao_dich', __name__, url_prefix='/transactions')

# Khởi tạo controller
controller = GiaoDichController()


# Routes cho GiaoDich Management
@giao_dich_bp.route('/')
def index():
    """GET /transactions - Danh sách giao dịch"""
    return controller.index()


@giao_dich_bp.route('/add', methods=['GET', 'POST'])
def create():
    """GET/POST /transactions/add - Thêm giao dịch mới"""
    return controller.create()


@giao_dich_bp.route('/<int:transaction_id>/edit', methods=['GET', 'POST'])
def edit(transaction_id):
    """GET/POST /transactions/<id>/edit - Sửa giao dịch"""
    return controller.edit(transaction_id)


@giao_dich_bp.route('/<int:transaction_id>/delete', methods=['POST'])
def delete(transaction_id):
    """POST /transactions/<id>/delete - Xóa giao dịch"""
    return controller.delete(transaction_id)
