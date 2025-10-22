"""
Dashboard Routes
"""
from flask import Blueprint, request, jsonify
from src.infrastructure.di import get_container
from src.presentation.web.controllers import DashboardController

# Create Blueprint
dashboard_bp = Blueprint('dashboard', __name__)


def _get_controller() -> DashboardController:
    """Get dashboard controller với DI"""
    container = get_container()
    dashboard_service = container.get('dashboard_service')
    return DashboardController(dashboard_service)


@dashboard_bp.route('/')
def index():
    """GET / - Dashboard home"""
    controller = _get_controller()
    return controller.index()


@dashboard_bp.route('/home')
def index_home():
    """GET /home - Alias to dashboard home (blueprint-backed)"""
    controller = _get_controller()
    return controller.index()


@dashboard_bp.route('/dashboard')
def index_dashboard_alias():
    """GET /dashboard - Alias to dashboard home (blueprint-backed)"""
    controller = _get_controller()
    return controller.index()


@dashboard_bp.route('/api/chart-data')
def get_chart_data():
    """GET /api/chart-data?period=30 - Lấy dữ liệu biểu đồ"""
    period = request.args.get('period', '30')
    controller = _get_controller()
    data = controller._get_income_vs_expenses_chart_data(period)
    return jsonify(data)



