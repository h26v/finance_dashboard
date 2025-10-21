"""
Report Routes
"""
from flask import Blueprint
from src.infrastructure.di import get_container
from src.presentation.web.controllers.report_controller import ReportController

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

