"""
Transaction Application Service - Use Cases cho Transaction
"""
from typing import List, Optional
from datetime import datetime

from src.domain.repositories import ITransactionRepository, IAccountRepository, ICategoryRepository
from src.domain.models import Transaction, Account
from src.domain.value_objects import Money, TransactionType
from src.domain.exceptions import TransactionNotFoundError, AccountNotFoundError
from src.infrastructure.persistence.unit_of_work import UnitOfWork


class TransactionApplicationService:
    """
    Application Service cho Transaction.
    
    Responsibility: CHỈ orchestration - KHÔNG có business logic.
    """
    
    def __init__(
        self,
        transaction_repo: ITransactionRepository,
        account_repo: IAccountRepository,
        category_repo: ICategoryRepository,
        uow: UnitOfWork
    ):
        """
        Khởi tạo service với dependencies được inject.
        
        Args:
            transaction_repo: Repository cho Transaction
            account_repo: Repository cho Account
            category_repo: Repository cho Category
            uow: Unit of Work
        """
        self._transaction_repo = transaction_repo
        self._account_repo = account_repo
        self._category_repo = category_repo
        self._uow = uow
    
    def get_all_transactions(self) -> List[Transaction]:
        """
        Use Case: Lấy tất cả transactions.
        
        Returns:
            List các Transaction
        """
        return self._transaction_repo.find_all()
    
    def get_transaction_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """
        Use Case: Lấy transaction theo ID.
        
        Returns:
            Transaction hoặc None
        """
        return self._transaction_repo.find_by_id(transaction_id)
    
    def get_transactions_by_account(self, account_id: int) -> List[Transaction]:
        """
        Use Case: Lấy transactions của một account.
        
        Returns:
            List transactions
        """
        return self._transaction_repo.find_by_account(account_id)
    
    def get_recent_transactions(self, limit: int = 10) -> List[Transaction]:
        """
        Use Case: Lấy transactions gần đây.
        
        Returns:
            List transactions
        """
        return self._transaction_repo.find_recent(limit)
    
    def create_transaction(
        self,
        transaction_type: str,
        amount: float,
        date_str: str,
        description: str,
        account_id: int,
        category_id: int
    ) -> int:
        """
        Use Case: Tạo transaction mới và update account balance.
        
        Args:
            transaction_type: Loại transaction ('Income' hoặc 'Expense')
            amount: Số tiền
            date_str: Ngày (format: YYYY-MM-DD)
            description: Mô tả
            account_id: ID của account
            category_id: ID của category
            
        Returns:
            ID của transaction mới
        """
        with self._uow:
            # Load account
            account = self._account_repo.find_by_id(account_id)
            if account is None:
                raise AccountNotFoundError(account_id)
            
            # Parse date
            if isinstance(date_str, str):
                date = datetime.strptime(date_str, '%Y-%m-%d')
            else:
                date = date_str
            
            # Create domain objects
            trans_type = TransactionType.from_string(transaction_type)
            money = Money(amount)
            
            # Create transaction
            if trans_type.is_income():
                transaction = Transaction.create_income(
                    amount=money,
                    date=date,
                    description=description,
                    account_id=account_id,
                    category_id=category_id
                )
                # Update account balance
                account.deposit(money)
            else:
                transaction = Transaction.create_expense(
                    amount=money,
                    date=date,
                    description=description,
                    account_id=account_id,
                    category_id=category_id
                )
                # Update account balance
                account.withdraw(money)
            
            # Persist
            saved_transaction = self._transaction_repo.save(transaction)
            self._account_repo.save(account)
            
            # Commit
            self._uow.commit()
            
            return saved_transaction.id
    
    def delete_transaction(self, transaction_id: int) -> None:
        """
        Use Case: Xóa transaction và revert account balance.
        
        Args:
            transaction_id: ID của transaction cần xóa
        """
        with self._uow:
            # Load transaction
            transaction = self._transaction_repo.find_by_id(transaction_id)
            if transaction is None:
                raise TransactionNotFoundError(transaction_id)
            
            # Load account
            account = self._account_repo.find_by_id(transaction.account_id)
            if account is None:
                raise AccountNotFoundError(transaction.account_id)
            
            # Revert account balance
            if transaction.is_income():
                # Was income, remove from balance
                account.withdraw(transaction.amount)
            else:
                # Was expense, add back to balance
                account.deposit(transaction.amount)
            
            # Delete transaction
            self._transaction_repo.delete(transaction)
            self._account_repo.save(account)
            
            # Commit
            self._uow.commit()



