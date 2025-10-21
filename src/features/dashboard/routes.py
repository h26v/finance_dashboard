"""
Dashboard & Reports Routes - Định nghĩa các URL endpoints
"""
from flask import Blueprint
from .controllers import DashboardController, ReportController

# Blueprint cho dashboard
dashboard_bp = Blueprint('dashboard', __name__)

# Blueprint cho reports
reports_bp = Blueprint('reports', __name__, url_prefix='/reports')

# Khởi tạo controllers
dashboard_controller = DashboardController()
report_controller = ReportController()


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
