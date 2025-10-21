"""
Transaction Routes - URL mappings với Dependency Injection

Routes CHỈ:
- Map URL to controller method
- Resolve dependencies từ Container
- Delegate to controller

KHÔNG có business logic!
"""
from flask import Blueprint
from src.infrastructure.di import get_container
from src.presentation.web.controllers.transaction_controller import TransactionController


# Create Blueprint
transactions_bp = Blueprint('transactions', __name__)


def _get_controller() -> TransactionController:
    """
    Helper function để get controller với dependencies.
    
    Returns:
        TransactionController với injected dependencies
    """
    container = get_container()
    transaction_service = container.get('transaction_service')
    account_service = container.get('account_service')
    category_repo = container.get('category_repo')
    
    return TransactionController(
        transaction_service,
        account_service,
        category_repo
    )


# === ROUTES ===

@transactions_bp.route('/')
def index():
    """GET /transactions - List transactions"""
    controller = _get_controller()
    return controller.index()


@transactions_bp.route('/add', methods=['GET', 'POST'])
def create():
    """GET/POST /transactions/add - Create transaction"""
    controller = _get_controller()
    return controller.create()


@transactions_bp.route('/<int:transaction_id>/edit', methods=['GET', 'POST'])
def edit(transaction_id):
    """GET/POST /transactions/<id>/edit - Edit transaction"""
    controller = _get_controller()
    return controller.edit(transaction_id)


@transactions_bp.route('/<int:transaction_id>/delete', methods=['POST'])
def delete(transaction_id):
    """POST /transactions/<id>/delete - Delete transaction"""
    controller = _get_controller()
    return controller.delete(transaction_id)



