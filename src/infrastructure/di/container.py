"""
Service Container - Dependency Injection Container

Pattern: Service Locator / DI Container
Centralized place để register và resolve dependencies.
"""
from typing import Dict, Any, Callable
from flask_sqlalchemy import SQLAlchemy

from src.infrastructure.persistence.unit_of_work import UnitOfWork
from src.infrastructure.persistence.repositories import (
    AccountRepositoryImpl,
    TransactionRepositoryImpl,
    LoanRepositoryImpl,
    CategoryRepositoryImpl
)
from src.application.services import (
    AccountApplicationService,
    TransactionApplicationService,
    LoanApplicationService,
    DashboardApplicationService
)


class ServiceContainer:
    """
    Dependency Injection Container.
    
    Quản lý tất cả dependencies và lifecycle của chúng.
    """
    
    def __init__(self, db: SQLAlchemy):
        """
        Khởi tạo container
        
        Args:
            db: SQLAlchemy instance
        """
        self._db = db
        self._services: Dict[str, Any] = {}
        self._factories: Dict[str, Callable] = {}
        
        # Auto-register tất cả services
        self._register_all()
    
    def _register_all(self):
        """Register tất cả dependencies"""
        self._register_repositories()
        self._register_application_services()
    
    def _register_repositories(self):
        """Register repository factories"""
        # Repositories are created per request (need fresh session)
        self._factories['account_repo'] = lambda: AccountRepositoryImpl(self._db.session)
        self._factories['transaction_repo'] = lambda: TransactionRepositoryImpl(self._db.session)
        self._factories['loan_repo'] = lambda: LoanRepositoryImpl(self._db.session)
        self._factories['category_repo'] = lambda: CategoryRepositoryImpl(self._db.session)
    
    def _register_application_services(self):
        """Register application service factories"""
        # Application services are created per request
        self._factories['account_service'] = lambda: AccountApplicationService(
            account_repo=self.get('account_repo'),
            category_repo=self.get('category_repo'),
            uow=UnitOfWork(self._db.session),
            transaction_repo=self.get('transaction_repo')
        )
        
        self._factories['transaction_service'] = lambda: TransactionApplicationService(
            transaction_repo=self.get('transaction_repo'),
            account_repo=self.get('account_repo'),
            category_repo=self.get('category_repo'),
            uow=UnitOfWork(self._db.session)
        )
        
        self._factories['loan_service'] = lambda: LoanApplicationService(
            loan_repo=self.get('loan_repo'),
            account_repo=self.get('account_repo'),
            uow=UnitOfWork(self._db.session)
        )
        
        self._factories['dashboard_service'] = lambda: DashboardApplicationService(
            account_repo=self.get('account_repo'),
            transaction_repo=self.get('transaction_repo'),
            loan_repo=self.get('loan_repo')
        )
    
    def get(self, service_name: str) -> Any:
        """
        Resolve dependency.
        
        Args:
            service_name: Tên service cần resolve
            
        Returns:
            Service instance
            
        Raises:
            KeyError: Nếu service không được register
        """
        # Check if factory exists
        if service_name in self._factories:
            # Create new instance mỗi lần (per-request scope)
            return self._factories[service_name]()
        
        # Check if singleton exists
        if service_name in self._services:
            return self._services[service_name]
        
        raise KeyError(f"Service '{service_name}' not found in container")
    
    def register_singleton(self, name: str, instance: Any):
        """
        Register một singleton service.
        
        Args:
            name: Tên service
            instance: Instance (sẽ được reuse)
        """
        self._services[name] = instance
    
    def register_factory(self, name: str, factory: Callable):
        """
        Register một factory function.
        
        Args:
            name: Tên service
            factory: Callable trả về instance mới
        """
        self._factories[name] = factory
    
    def has(self, service_name: str) -> bool:
        """Kiểm tra service có được register không"""
        return service_name in self._services or service_name in self._factories


# Global container instance (will be initialized in app.py)
_container: ServiceContainer = None


def init_container(db: SQLAlchemy) -> ServiceContainer:
    """
    Initialize global container.
    
    Args:
        db: SQLAlchemy instance
        
    Returns:
        ServiceContainer
    """
    global _container
    _container = ServiceContainer(db)
    return _container


def get_container() -> ServiceContainer:
    """
    Get global container instance.
    
    Returns:
        ServiceContainer
        
    Raises:
        RuntimeError: Nếu container chưa được initialize
    """
    if _container is None:
        raise RuntimeError("Container not initialized. Call init_container() first.")
    return _container

