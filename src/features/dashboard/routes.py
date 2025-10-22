"""
Dashboard & Reports Routes - Định nghĩa các URL endpoints
"""
from flask import Blueprint
from .controllers import DashboardController, ReportController
from src.features.reports.export_controller import ExportController

# Blueprint cho dashboard
dashboard_bp = Blueprint('dashboard', __name__)

# Blueprint cho reports
reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

# Khởi tạo controllers
dashboard_controller = DashboardController()
report_controller = ReportController()
export_controller = ExportController()


# Dashboard Routes
@dashboard_bp.route('/')
def index():
    """GET / - Trang chủ dashboard"""
    return dashboard_controller.index()


# Reports Routes
@reports_bp.route('/')
def index_reports():
    """GET /reports - Trang báo cáo"""
    return report_controller.index()


# Export Routes
@reports_bp.route('/export/transactions/excel')
def export_transactions_excel():
    """GET /reports/export/transactions/excel - Xuất giao dịch ra Excel"""
    return export_controller.export_transactions_excel()


@reports_bp.route('/export/transactions/csv')
def export_transactions_csv():
    """GET /reports/export/transactions/csv - Xuất giao dịch ra CSV"""
    return export_controller.export_transactions_csv()


@reports_bp.route('/export/accounts/excel')
def export_accounts_excel():
    """GET /reports/export/accounts/excel - Xuất tài khoản ra Excel"""
    return export_controller.export_accounts_excel()


@reports_bp.route('/export/loans/excel')
def export_loans_excel():
    """GET /reports/export/loans/excel - Xuất khoản nợ ra Excel"""
    return export_controller.export_loans_excel()
