"""
Transfer Domain Service - Complex business logic for money transfers
"""
from typing import Tuple
from datetime import datetime
from ..models import Account, Transaction, Category
from ..value_objects import Money, TransactionType
from ..exceptions import TransferToSameAccountError, InsufficientFundsError


class TransferDomainService:
    """
    Domain Service cho chuyển tiền giữa các tài khoản.
    
    Đây là Domain Service vì logic này liên quan đến 2 Account entities
    và không thuộc về responsibility của Account riêng lẻ.
    """
    
    @staticmethod
    def transfer_money(
        from_account: Account,
        to_account: Account,
        amount: Money,
        description: str,
        transfer_category: Category,
        transfer_date: datetime = None
    ) -> Tuple[Transaction, Transaction]:
        """
        Thực hiện chuyển tiền giữa 2 tài khoản.
        
        Business Rules:
        1. Không được chuyển đến cùng tài khoản
        2. Tài khoản nguồn phải có đủ tiền
        3. Tạo 2 transactions: rút và nạp
        4. Cập nhật số dư cả 2 tài khoản
        
        Args:
            from_account: Tài khoản nguồn
            to_account: Tài khoản đích
            amount: Số tiền chuyển
            description: Mô tả
            transfer_category: Category cho transfer
            transfer_date: Ngày chuyển (mặc định hôm nay)
            
        Returns:
            Tuple (transaction_out, transaction_in)
            
        Raises:
            TransferToSameAccountError: Nếu chuyển đến cùng tài khoản
            InsufficientFundsError: Nếu số dư không đủ
        """
        # Validate
        if from_account == to_account:
            raise TransferToSameAccountError()
        
        if not from_account.can_withdraw(amount):
            raise InsufficientFundsError(
                required=amount.value,
                available=from_account.balance.value
            )
        
        # Default date
        if transfer_date is None:
            transfer_date = datetime.now()
        
        # Validate accounts have IDs
        if from_account.id is None:
            raise ValueError("Source account must have an ID")
        if to_account.id is None:
            raise ValueError("Destination account must have an ID")
        if transfer_category.id is None:
            raise ValueError("Transfer category must have an ID")
        
        # Business logic: Withdraw from source
        from_account.withdraw(amount)
        
        # Business logic: Deposit to destination
        to_account.deposit(amount)
        
        # Create transactions for audit trail
        transaction_out = Transaction.create_transfer(
            amount=amount,
            date=transfer_date,
            description=f"Chuyển đến {to_account.name}: {description}",
            account_id=from_account.id,
            category_id=transfer_category.id
        )
        
        transaction_in = Transaction.create_transfer(
            amount=amount,
            date=transfer_date,
            description=f"Chuyển từ {from_account.name}: {description}",
            account_id=to_account.id,
            category_id=transfer_category.id
        )
        
        return transaction_out, transaction_in
    
    @staticmethod
    def can_transfer(
        from_account: Account,
        to_account: Account,
        amount: Money
    ) -> Tuple[bool, str]:
        """
        Kiểm tra có thể chuyển tiền không.
        
        Returns:
            Tuple (can_transfer: bool, reason: str)
        """
        if from_account == to_account:
            return False, "Không thể chuyển đến cùng tài khoản"
        
        if not from_account.can_withdraw(amount):
            return False, f"Số dư không đủ (có {from_account.balance}, cần {amount})"
        
        return True, "OK"



