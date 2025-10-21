"""
Account Routes - URL mappings với Dependency Injection

Routes CHỈ:
- Map URL to controller method
- Resolve dependencies từ Container
- Delegate to controller

KHÔNG có business logic!
"""
from flask import Blueprint
from src.infrastructure.di import get_container
from src.presentation.web.controllers import AccountController

# Create Blueprint
accounts_bp = Blueprint('accounts', __name__)


def _get_controller() -> AccountController:
    """
    Helper function để get controller với dependencies.
    
    Returns:
        AccountController với injected dependencies
    """
    container = get_container()
    account_service = container.get('account_service')
    return AccountController(account_service)


# === ROUTES ===

@accounts_bp.route('/')
def index():
    """GET /accounts - List accounts"""
    controller = _get_controller()
    return controller.index()


@accounts_bp.route('/add', methods=['GET', 'POST'])
def create():
    """GET/POST /accounts/add - Create account"""
    controller = _get_controller()
    return controller.create()


@accounts_bp.route('/<int:account_id>/edit', methods=['GET', 'POST'])
def edit(account_id):
    """GET/POST /accounts/<id>/edit - Edit account"""
    controller = _get_controller()
    return controller.edit(account_id)


@accounts_bp.route('/<int:account_id>/delete', methods=['POST'])
def delete(account_id):
    """POST /accounts/<id>/delete - Delete account"""
    controller = _get_controller()
    return controller.delete(account_id)


@accounts_bp.route('/transfer', methods=['GET', 'POST'])
def transfer():
    """GET/POST /accounts/transfer - Transfer money"""
    controller = _get_controller()
    return controller.transfer()



