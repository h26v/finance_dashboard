"""
Reports Routes - Định nghĩa các URL endpoints cho Reports & Export
"""
from flask import Blueprint
from .controllers import ExportController

# Tạo Blueprint cho reports
reports_bp = Blueprint('reports_feature', __name__, url_prefix='/reports/export')

# Khởi tạo controller
export_controller = ExportController()


# Export Routes
@reports_bp.route('/transactions/excel')
def export_transactions_excel():
    """GET /reports/export/transactions/excel - Xuất giao dịch ra Excel"""
    return export_controller.export_transactions_excel()


@reports_bp.route('/transactions/csv')
def export_transactions_csv():
    """GET /reports/export/transactions/csv - Xuất giao dịch ra CSV"""
    return export_controller.export_transactions_csv()


@reports_bp.route('/accounts/excel')
def export_accounts_excel():
    """GET /reports/export/accounts/excel - Xuất tài khoản ra Excel"""
    return export_controller.export_accounts_excel()


@reports_bp.route('/loans/excel')
def export_loans_excel():
    """GET /reports/export/loans/excel - Xuất khoản nợ ra Excel"""
    return export_controller.export_loans_excel()
