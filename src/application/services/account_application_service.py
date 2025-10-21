"""
Account Application Service - Use Cases cho Account
"""
from typing import List, Optional, Dict
from datetime import datetime

from src.domain.repositories import IAccountRepository, ICategoryRepository, ITransactionRepository
from src.domain.models import Account
from src.domain.value_objects import Money, AccountType
from src.domain.services import TransferDomainService
from src.domain.exceptions import AccountNotFoundError
from src.infrastructure.persistence.unit_of_work import UnitOfWork


class AccountApplicationService:
    """
    Application Service cho Account.
    
    Responsibility: CHỈ orchestration - KHÔNG có business logic.
    Business logic thuộc về Domain Models và Domain Services.
    """
    
    def __init__(
        self,
        account_repo: IAccountRepository,
        category_repo: ICategoryRepository,
        uow: UnitOfWork,
        transaction_repo: Optional[ITransactionRepository] = None
    ):
        """
        Khởi tạo service với dependencies được inject.
        
        Args:
            account_repo: Repository cho Account
            category_repo: Repository cho Category
            uow: Unit of Work
            transaction_repo: Repository cho Transaction (optional, cho check dependencies)
        """
        self._account_repo = account_repo
        self._category_repo = category_repo
        self._uow = uow
        self._transaction_repo = transaction_repo
    
    def get_all_accounts(self) -> List[Account]:
        """
        Use Case: Lấy danh sách tất cả accounts.
        
        Returns:
            List các Account
        """
        return self._account_repo.find_all()
    
    def get_account_by_id(self, account_id: int) -> Optional[Account]:
        """
        Use Case: Lấy account theo ID.
        
        Returns:
            Account hoặc None
        """
        return self._account_repo.find_by_id(account_id)
    
    def create_account(
        self,
        name: str,
        account_type_str: str,
        initial_balance: float
    ) -> int:
        """
        Use Case: Tạo account mới.
        
        Args:
            name: Tên account
            account_type_str: Loại account (string)
            initial_balance: Số dư ban đầu
            
        Returns:
            ID của account mới
        """
        with self._uow:
            # Create domain objects
            account_type = AccountType.from_string(account_type_str)
            balance = Money(initial_balance)
            
            # Domain logic: Create account
            account = Account.create(name, account_type, balance)
            
            # Persist
            saved_account = self._account_repo.save(account)
            
            # Commit transaction
            self._uow.commit()
            
            return saved_account.id
    
    def update_account(
        self,
        account_id: int,
        name: str,
        account_type_str: str,
        balance: float
    ) -> None:
        """
        Use Case: Cập nhật account.
        
        Args:
            account_id: ID của account
            name: Tên mới
            account_type_str: Loại mới
            balance: Số dư mới
        """
        with self._uow:
            # Load domain object
            account = self._account_repo.find_by_id(account_id)
            if account is None:
                raise AccountNotFoundError(account_id)
            
            # Domain logic: Update
            account.update_name(name)
            account.update_type(AccountType.from_string(account_type_str))
            account.set_balance(Money(balance))
            
            # Persist
            self._account_repo.save(account)
            
            # Commit
            self._uow.commit()
    
    def delete_account(self, account_id: int) -> None:
        """
        Use Case: Xóa account.
        
        Args:
            account_id: ID của account cần xóa
            
        Raises:
            AccountNotFoundError: Nếu account không tồn tại
            ValueError: Nếu account có transactions (không thể xóa)
        """
        with self._uow:
            account = self._account_repo.find_by_id(account_id)
            if account is None:
                raise AccountNotFoundError(account_id)
            
            # Business Rule: Không xóa nếu có transactions
            if self._transaction_repo:
                transactions = self._transaction_repo.find_by_account(account_id)
                if transactions:
                    raise ValueError(
                        f"Không thể xóa tài khoản '{account.name}' vì đã có {len(transactions)} giao dịch liên quan. "
                        "Vui lòng xóa tất cả giao dịch trước khi xóa tài khoản."
                    )
            
            self._account_repo.delete(account)
            self._uow.commit()
    
    def transfer_money(
        self,
        from_account_id: int,
        to_account_id: int,
        amount: float,
        description: str
    ) -> Dict:
        """
        Use Case: Chuyển tiền giữa 2 accounts.
        
        Args:
            from_account_id: ID tài khoản nguồn
            to_account_id: ID tài khoản đích
            amount: Số tiền
            description: Mô tả
            
        Returns:
            Dict với thông tin transfer
        """
        with self._uow:
            # Load domain objects
            from_account = self._account_repo.find_by_id(from_account_id)
            to_account = self._account_repo.find_by_id(to_account_id)
            
            if from_account is None:
                raise AccountNotFoundError(from_account_id)
            if to_account is None:
                raise AccountNotFoundError(to_account_id)
            
            # Get or create Transfer category
            transfer_category = self._category_repo.find_by_name('Transfer')
            if not transfer_category:
                from src.domain.models import Category
                from src.domain.value_objects import TransactionType
                transfer_category = Category.create('Transfer', TransactionType.TRANSFER)
                transfer_category = self._category_repo.save(transfer_category)
                # Flush để category có ID trước khi tạo transactions
                self._uow.session.flush()
                # Query lại để đảm bảo có ID
                transfer_category = self._category_repo.find_by_name('Transfer')
                if not transfer_category or not transfer_category.id:
                    raise ValueError("Cannot create Transfer category")
            
            # Domain Service: Complex business logic
            transaction_out, transaction_in = TransferDomainService.transfer_money(
                from_account=from_account,
                to_account=to_account,
                amount=Money(amount),
                description=description,
                transfer_category=transfer_category,
                transfer_date=datetime.now()
            )
            
            # Persist all changes
            self._account_repo.save(from_account)
            self._account_repo.save(to_account)
            
            # Persist transactions (will be done by transaction repo)
            from src.infrastructure.persistence.repositories import TransactionRepositoryImpl
            transaction_repo = TransactionRepositoryImpl(self._uow.session)
            transaction_repo.save(transaction_out)
            transaction_repo.save(transaction_in)
            
            # Commit
            self._uow.commit()
            
            return {
                'from_account': from_account.name,
                'to_account': to_account.name,
                'amount': amount,
                'description': description
            }
    
    def get_total_balance(self) -> float:
        """
        Use Case: Tính tổng số dư tất cả accounts.
        
        Returns:
            Tổng số dư
        """
        accounts = self._account_repo.find_all()
        total = Money.zero()
        
        for account in accounts:
            total = total.add(account.balance)
        
        return total.value



