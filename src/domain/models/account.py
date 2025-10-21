"""
Account Entity - Rich Domain Model with Business Logic
"""
from typing import Optional
from datetime import datetime
from ..value_objects import Money, AccountType
from ..exceptions import (
    InvalidAmountError,
    InsufficientFundsError,
    EmptyFieldError
)


class Account:
    """
    Account Entity - Đại diện cho tài khoản tài chính.
    
    Rich Domain Model: Chứa tất cả business logic liên quan đến Account.
    Immutable ID, mutable state (balance).
    """
    
    def __init__(
        self,
        account_id: Optional[int],
        name: str,
        account_type: AccountType,
        balance: Money,
        created_at: Optional[datetime] = None
    ):
        """
        Khởi tạo Account
        
        Args:
            account_id: ID của account (None nếu chưa persist)
            name: Tên tài khoản
            account_type: Loại tài khoản (Value Object)
            balance: Số dư (Value Object)
            created_at: Thời gian tạo
        """
        # Validation
        if not name or not name.strip():
            raise EmptyFieldError('name')
        
        self._id = account_id
        self._name = name.strip()
        self._type = account_type
        self._balance = balance
        self._created_at = created_at or datetime.now()
        
        # Domain validation
        if self._balance.is_negative():
            raise InvalidAmountError(balance)
    
    # === Properties (Read-only từ bên ngoài) ===
    
    @property
    def id(self) -> Optional[int]:
        """Account ID (immutable)"""
        return self._id
    
    @property
    def name(self) -> str:
        """Tên tài khoản"""
        return self._name
    
    @property
    def account_type(self) -> AccountType:
        """Loại tài khoản"""
        return self._type
    
    @property
    def type(self) -> str:
        """Loại tài khoản (alias cho template)"""
        return self._type.value
    
    @property
    def balance(self) -> Money:
        """Số dư hiện tại"""
        return self._balance
    
    @property
    def created_at(self) -> datetime:
        """Thời gian tạo"""
        return self._created_at
    
    # === Business Methods (Behavior) ===
    
    def deposit(self, amount: Money) -> None:
        """
        Nạp tiền vào tài khoản.
        
        Business Rule: Số tiền phải dương.
        
        Args:
            amount: Số tiền cần nạp
            
        Raises:
            InvalidAmountError: Nếu amount <= 0
        """
        if not amount.is_positive():
            raise InvalidAmountError(amount)
        
        self._balance = self._balance.add(amount)
    
    def withdraw(self, amount: Money) -> None:
        """
        Rút tiền từ tài khoản.
        
        Business Rules:
        - Số tiền phải dương
        - Số dư phải đủ
        
        Args:
            amount: Số tiền cần rút
            
        Raises:
            InvalidAmountError: Nếu amount <= 0
            InsufficientFundsError: Nếu số dư không đủ
        """
        if not amount.is_positive():
            raise InvalidAmountError(amount)
        
        if self._balance.is_less_than(amount):
            raise InsufficientFundsError(
                required=amount.value,
                available=self._balance.value
            )
        
        self._balance = self._balance.subtract(amount)
    
    def can_withdraw(self, amount: Money) -> bool:
        """
        Kiểm tra có thể rút tiền không.
        
        Args:
            amount: Số tiền muốn rút
            
        Returns:
            True nếu có thể rút, False nếu không
        """
        return (
            amount.is_positive() and
            self._balance.is_greater_or_equal(amount)
        )
    
    def update_name(self, new_name: str) -> None:
        """
        Cập nhật tên tài khoản.
        
        Args:
            new_name: Tên mới
            
        Raises:
            EmptyFieldError: Nếu tên trống
        """
        if not new_name or not new_name.strip():
            raise EmptyFieldError('name')
        
        self._name = new_name.strip()
    
    def update_type(self, new_type: AccountType) -> None:
        """
        Cập nhật loại tài khoản.
        
        Args:
            new_type: Loại mới
        """
        self._type = new_type
    
    def set_balance(self, new_balance: Money) -> None:
        """
        Đặt số dư mới (dùng cho admin adjustments).
        
        Business Rule: Số dư không được âm.
        
        Args:
            new_balance: Số dư mới
            
        Raises:
            InvalidAmountError: Nếu số dư âm
        """
        if new_balance.is_negative():
            raise InvalidAmountError(new_balance)
        
        self._balance = new_balance
    
    def has_sufficient_funds(self, amount: Money) -> bool:
        """Kiểm tra số dư có đủ không"""
        return self._balance.is_greater_or_equal(amount)
    
    # === Factory Methods ===
    
    @classmethod
    def create(
        cls,
        name: str,
        account_type: AccountType,
        initial_balance: Money = None
    ) -> 'Account':
        """
        Factory method để tạo Account mới.
        
        Args:
            name: Tên tài khoản
            account_type: Loại tài khoản
            initial_balance: Số dư ban đầu (mặc định 0)
            
        Returns:
            Account instance mới
        """
        if initial_balance is None:
            initial_balance = Money.zero()
        
        return cls(
            account_id=None,  # Chưa có ID (chưa persist)
            name=name,
            account_type=account_type,
            balance=initial_balance
        )
    
    # === Equality and Representation ===
    
    def __eq__(self, other) -> bool:
        """
        Equality based on ID.
        2 accounts bằng nhau nếu có cùng ID.
        """
        if not isinstance(other, Account):
            return False
        
        # Nếu cả 2 đều chưa có ID, không bằng nhau
        if self._id is None or other._id is None:
            return False
        
        return self._id == other._id
    
    def __hash__(self) -> int:
        """Hash based on ID"""
        if self._id is None:
            return hash(id(self))  # Use memory address for transient objects
        return hash(self._id)
    
    def __repr__(self) -> str:
        return (
            f"Account(id={self._id}, name='{self._name}', "
            f"type={self._type}, balance={self._balance})"
        )
    
    def __str__(self) -> str:
        return f"{self._name} ({self._type}): {self._balance}"



