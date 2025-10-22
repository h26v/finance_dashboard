"""
Report Routes
"""
from flask import Blueprint
from src.infrastructure.di import get_container
from src.presentation.web.controllers.report_controller import ReportController
from src.features.reports.controllers import ExportController

# Create Blueprint
reports_bp = Blueprint('reports', __name__)


def _get_controller() -> ReportController:
    """Get report controller với DI"""
    container = get_container()
    dashboard_service = container.get('dashboard_service')
    return ReportController(dashboard_service)


@reports_bp.route('/')
def index():
    """GET /reports - Báo cáo tổng quan"""
    controller = _get_controller()
    return controller.index()


# Export Routes
@reports_bp.route('/export/transactions/excel')
def export_transactions_excel():
    """GET /reports/export/transactions/excel - Xuất giao dịch ra Excel"""
    export_controller = ExportController()
    return export_controller.export_transactions_excel()


@reports_bp.route('/export/transactions/csv')
def export_transactions_csv():
    """GET /reports/export/transactions/csv - Xuất giao dịch ra CSV"""
    export_controller = ExportController()
    return export_controller.export_transactions_csv()


@reports_bp.route('/export/accounts/excel')
def export_accounts_excel():
    """GET /reports/export/accounts/excel - Xuất tài khoản ra Excel"""
    export_controller = ExportController()
    return export_controller.export_accounts_excel()


@reports_bp.route('/export/loans/excel')
def export_loans_excel():
    """GET /reports/export/loans/excel - Xuất khoản nợ ra Excel"""
    export_controller = ExportController()
    return export_controller.export_loans_excel()

