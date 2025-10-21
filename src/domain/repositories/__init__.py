"""
Repository Interfaces - Abstraction for data access

Đây là interfaces (ABC) trong Domain Layer.
Infrastructure Layer sẽ implement các interfaces này.
"""
from .account_repository import IAccountRepository
from .transaction_repository import ITransactionRepository
from .loan_repository import ILoanRepository
from .category_repository import ICategoryRepository

__all__ = [
    'IAccountRepository',
    'ITransactionRepository',
    'ILoanRepository',
    'ICategoryRepository',
]



