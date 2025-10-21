"""
Application Factory - NEW Architecture với Clean Architecture + DDD

Đây là file app.py MỚI sử dụng kiến trúc đã refactor.
File này demo cách wire tất cả components lại với nhau.
"""
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from src.models import db  # USE OLD DB - features are using this!
from src.infrastructure.di import init_container, get_container
from config import config


def create_app(config_name='development'):
    """
    Application Factory Pattern
    
    Args:
        config_name: Configuration name ('development', 'production', 'testing')
    
    Returns:
        Flask application instance với Clean Architecture
    """
    # === 1. CREATE FLASK APP ===
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # === 2. INITIALIZE DATABASE (Infrastructure Layer) ===
    db.init_app(app)
    
    # === 3. INITIALIZE DEPENDENCY INJECTION CONTAINER ===
    with app.app_context():
        # Create tables từ ORM models
        db.create_all()
        
        # Initialize DI Container
        container = init_container(db)
        
        # Seed data (nếu cần)
        seed_database_if_empty(container)
    
    # === 4. REGISTER BLUEPRINTS (Presentation Layer) ===
    register_blueprints(app)
    
    # === 5. ERROR HANDLERS ===
    register_error_handlers(app)

    # === 6. CONTEXT PROCESSORS & REQUEST HOOKS ===
    register_context_processors(app)
    register_request_hooks(app)
    
    return app


def seed_database_if_empty(container):
    """
    Seed database với sample data nếu empty.
    
    Args:
        container: DI Container
    """
    try:
        account_service = container.get('account_service')
        accounts = account_service.get_all_accounts()
        
        if not accounts:
            print("Database empty, seeding sample data...")
            seed_sample_data(container)
            print("Seeding completed!")

        ensure_default_admin_user()
    except Exception as e:
        print(f"Error seeding data: {e}")


def seed_sample_data(container):
    """
    Tạo sample data sử dụng Domain Models và Application Services.
    
    Args:
        container: DI Container
    """
    from datetime import datetime, timedelta
    from src.domain.models import Category
    from src.domain.value_objects import TransactionType
    
    # Get services and repos
    account_service = container.get('account_service')
    category_repo = container.get('category_repo')
    
    # Create accounts
    account1_id = account_service.create_account(
        name='Tài khoản Ngân hàng',
        account_type_str='Bank',
        initial_balance=20580.50
    )
    
    account2_id = account_service.create_account(
        name='Ví tiền mặt',
        account_type_str='Cash',
        initial_balance=500.0
    )
    
    # Create categories
    categories_data = [
        ('Lương', TransactionType.INCOME),
        ('Tiền thưởng', TransactionType.INCOME),
        ('Đầu tư', TransactionType.INCOME),
        ('Ăn uống', TransactionType.EXPENSE),
        ('Mua sắm', TransactionType.EXPENSE),
        ('Giải trí', TransactionType.EXPENSE),
        ('Đi lại', TransactionType.EXPENSE),
        ('Hóa đơn', TransactionType.EXPENSE),
    ]
    
    for name, trans_type in categories_data:
        category = Category(
            category_id=None,
            name=name,
            transaction_type=trans_type
        )
        category_repo.save(category)
    
    print(f"Created accounts: {account1_id}, {account2_id}")
    print(f"Created {len(categories_data)} categories")


def ensure_default_admin_user():
    """Đảm bảo có tài khoản quản trị mặc định"""
    from src.models import User

    if User.query.first():
        return

    default_email = 'admin@example.com'
    default_password = 'admin123'

    user = User(email=default_email)
    user.set_password(default_password)
    db.session.add(user)

    try:
        db.session.commit()
        print(
            "Created default admin user -> "
            f"{default_email} / {default_password}"
        )
    except Exception as exc:  # pylint: disable=broad-except
        db.session.rollback()
        print(f"Error creating default admin user: {exc}")


def register_blueprints(app):
    """
    Register all blueprints (routes).
    
    Args:
        app: Flask app
    """
    # Import blueprints
    from src.presentation.web.routes.account_routes import accounts_bp
    from src.presentation.web.routes.auth_routes import auth_bp
    from src.presentation.web.routes.dashboard_routes import dashboard_bp
    from src.presentation.web.routes.transaction_routes import transactions_bp
    from src.presentation.web.routes.report_routes import reports_bp
    from src.features.loans.routes import loans_bp
    
    # Register
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/')
    app.register_blueprint(accounts_bp, url_prefix='/accounts')
    app.register_blueprint(transactions_bp, url_prefix='/transactions')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(loans_bp, url_prefix='/loans')
    
    print("Blueprints registered:")
    print("  - Auth: /auth")
    print("  - Dashboard: /")
    print("  - Accounts: /accounts")
    print("  - Transactions: /transactions")
    print("  - Reports: /reports")
    print("  - Loans: /loans")


def register_error_handlers(app):
    """
    Register error handlers.
    
    Args:
        app: Flask app
    """
    from src.domain.exceptions import (
        DomainException,
        InsufficientFundsError,
        AccountNotFoundError
    )
    
    @app.errorhandler(DomainException)
    def handle_domain_exception(error):
        """Handle domain exceptions"""
        return render_template(
            'error.html',
            error_message=str(error),
            error_type="Business Rule Violation"
        ), 400
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404"""
        return render_template(
            'error.html',
            error_message="Page not found",
            error_type="404 Not Found"
        ), 404
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle 500"""
        return render_template(
            'error.html',
            error_message="Internal server error",
            error_type="500 Internal Server Error"
        ), 500


def register_context_processors(app):
    """Inject authentication context into templates"""

    @app.context_processor
    def inject_user_context():
        return {
            'is_authenticated': bool(session.get('user_id')),
            'current_user_email': session.get('user_email')
        }


def register_request_hooks(app):
    """Global request hooks for authentication"""

    @app.before_request
    def require_login():
        if app.config.get('LOGIN_DISABLED'):
            return

        endpoint = request.endpoint

        if not endpoint:
            return

        if endpoint in {'auth.login', 'auth.register'}:
            return

        if endpoint.startswith('static'):
            return

        if session.get('user_id'):
            return

        wants_json = (
            request.accept_mimetypes.best == 'application/json'
            or request.path.startswith('/api/')
        )

        if wants_json:
            return jsonify({'message': 'Unauthorized'}), 401

        return redirect(url_for('auth.login'))


# === EXAMPLE ROUTES (Temporary - should be in blueprints) ===

def create_example_routes(app):
    """
    Example routes showing how to use new architecture.
    These should be moved to proper blueprints.
    """
    
    @app.route('/')
    def index():
        """Dashboard"""
        container = get_container()
        dashboard_service = container.get('dashboard_service')
        
        stats = dashboard_service.get_summary_stats()
        
        return render_template('dashboard.html', stats=stats)
    
    @app.route('/accounts')
    def list_accounts():
        """List all accounts"""
        container = get_container()
        account_service = container.get('account_service')
        
        accounts = account_service.get_all_accounts()
        total_balance = account_service.get_total_balance()
        
        return render_template(
            'accounts.html',
            accounts=accounts,
            total_balance=total_balance
        )
    
    @app.route('/accounts/create', methods=['GET', 'POST'])
    def create_account():
        """Create new account"""
        from flask import request, redirect, url_for, flash
        
        if request.method == 'POST':
            try:
                container = get_container()
                account_service = container.get('account_service')
                
                account_id = account_service.create_account(
                    name=request.form.get('name'),
                    account_type_str=request.form.get('type'),
                    initial_balance=float(request.form.get('balance', 0))
                )
                
                flash(f'Account created successfully! (ID: {account_id})', 'success')
                return redirect(url_for('list_accounts'))
                
            except Exception as e:
                flash(f'Error: {str(e)}', 'error')
                return redirect(url_for('create_account'))
        
        return render_template('add_account.html')
    
    @app.route('/accounts/<int:account_id>/delete', methods=['POST'])
    def delete_account(account_id):
        """Delete account"""
        from flask import redirect, url_for, flash
        
        try:
            container = get_container()
            account_service = container.get('account_service')
            
            account_service.delete_account(account_id)
            flash('Account deleted successfully!', 'success')
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
        
        return redirect(url_for('list_accounts'))


# === MAIN ===

if __name__ == '__main__':
    """
    Entry point for development server.
    
    PRODUCTION: Use gunicorn or similar WSGI server instead:
        gunicorn -w 4 -b 0.0.0.0:5000 "app_new:create_app()"
    """
    app = create_app('development')
    
    # Add example routes (temporary)
    with app.app_context():
        create_example_routes(app)
    
    print("\n" + "="*60)
    print("🚀 Finance Dashboard - NEW Architecture")
    print("="*60)
    print("✅ Clean Architecture with DDD")
    print("✅ Rich Domain Models")
    print("✅ Repository Pattern")
    print("✅ Unit of Work")
    print("✅ Dependency Injection")
    print("="*60)
    print("Server running at: http://localhost:5000")
    print("="*60 + "\n")
    
    # Run development server
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=False  # Disable on Windows to avoid issues
    )

