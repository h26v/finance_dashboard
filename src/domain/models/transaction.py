"""
Transaction Entity - Rich Domain Model for financial transactions
"""
from typing import Optional
from datetime import datetime
from ..value_objects import Money, TransactionType
from ..exceptions import InvalidAmountError, EmptyFieldError


class Transaction:
    """
    Transaction Entity - Đại diện cho giao dịch tài chính.
    
    Rich Domain Model với business logic.
    Immutable sau khi tạo (để đảm bảo audit trail).
    """
    
    def __init__(
        self,
        transaction_id: Optional[int],
        transaction_type: TransactionType,
        amount: Money,
        date: datetime,
        description: str,
        account_id: int,
        category_id: int,
        created_at: Optional[datetime] = None
    ):
        """
        Khởi tạo Transaction
        
        Args:
            transaction_id: ID của transaction
            transaction_type: Loại giao dịch
            amount: Số tiền
            date: Ngày giao dịch
            description: Mô tả
            account_id: ID tài khoản liên quan
            category_id: ID danh mục
            created_at: Thời gian tạo record
        """
        # Validation
        if not amount.is_positive():
            raise InvalidAmountError(amount)
        
        if not description or not description.strip():
            raise EmptyFieldError('description')
        
        if account_id is None:
            raise ValueError("account_id cannot be None")
        
        if category_id is None:
            raise ValueError("category_id cannot be None")
        
        self._id = transaction_id
        self._type = transaction_type
        self._amount = amount
        self._date = date
        self._description = description.strip()
        self._account_id = account_id
        self._category_id = category_id
        self._created_at = created_at or datetime.now()
    
    # === Properties ===
    
    @property
    def id(self) -> Optional[int]:
        """Transaction ID"""
        return self._id
    
    @property
    def transaction_type(self) -> TransactionType:
        """Loại giao dịch"""
        return self._type
    
    @property
    def type(self) -> str:
        """Loại giao dịch dưới dạng string (để dùng trong template)"""
        return self._type.value
    
    @property
    def amount(self) -> Money:
        """Số tiền"""
        return self._amount
    
    @property
    def date(self) -> datetime:
        """Ngày giao dịch"""
        return self._date
    
    @property
    def description(self) -> str:
        """Mô tả"""
        return self._description
    
    @property
    def account_id(self) -> int:
        """ID tài khoản"""
        return self._account_id
    
    @property
    def category_id(self) -> int:
        """ID danh mục"""
        return self._category_id
    
    @property
    def created_at(self) -> datetime:
        """Thời gian tạo"""
        return self._created_at
    
    # === Business Methods ===
    
    def is_income(self) -> bool:
        """Kiểm tra có phải thu nhập không"""
        return self._type.is_income()
    
    def is_expense(self) -> bool:
        """Kiểm tra có phải chi tiêu không"""
        return self._type.is_expense()
    
    def is_transfer(self) -> bool:
        """Kiểm tra có phải chuyển khoản không"""
        return self._type.is_transfer()
    
    def get_signed_amount(self) -> Money:
        """
        Trả về số tiền có dấu.
        
        Returns:
            - Dương nếu là thu nhập
            - Âm nếu là chi tiêu
        """
        if self.is_expense():
            return self._amount.negate()
        return self._amount
    
    def is_on_date(self, target_date: datetime) -> bool:
        """Kiểm tra giao dịch có trong ngày target_date không"""
        return (
            self._date.year == target_date.year and
            self._date.month == target_date.month and
            self._date.day == target_date.day
        )
    
    def is_in_month(self, year: int, month: int) -> bool:
        """Kiểm tra giao dịch có trong tháng không"""
        return self._date.year == year and self._date.month == month
    
    def update_description(self, new_description: str) -> None:
        """
        Cập nhật mô tả (chỉ cho phép chỉnh sửa description)
        
        Args:
            new_description: Mô tả mới
        """
        if not new_description or not new_description.strip():
            raise EmptyFieldError('description')
        self._description = new_description.strip()
    
    # === Factory Methods ===
    
    @classmethod
    def create_income(
        cls,
        amount: Money,
        date: datetime,
        description: str,
        account_id: int,
        category_id: int
    ) -> 'Transaction':
        """Factory method tạo transaction thu nhập"""
        return cls(
            transaction_id=None,
            transaction_type=TransactionType.INCOME,
            amount=amount,
            date=date,
            description=description,
            account_id=account_id,
            category_id=category_id
        )
    
    @classmethod
    def create_expense(
        cls,
        amount: Money,
        date: datetime,
        description: str,
        account_id: int,
        category_id: int
    ) -> 'Transaction':
        """Factory method tạo transaction chi tiêu"""
        return cls(
            transaction_id=None,
            transaction_type=TransactionType.EXPENSE,
            amount=amount,
            date=date,
            description=description,
            account_id=account_id,
            category_id=category_id
        )
    
    @classmethod
    def create_transfer(
        cls,
        amount: Money,
        date: datetime,
        description: str,
        account_id: int,
        category_id: int
    ) -> 'Transaction':
        """Factory method tạo transaction chuyển khoản"""
        return cls(
            transaction_id=None,
            transaction_type=TransactionType.TRANSFER,
            amount=amount,
            date=date,
            description=description,
            account_id=account_id,
            category_id=category_id
        )
    
    # === Equality ===
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Transaction):
            return False
        if self._id is None or other._id is None:
            return False
        return self._id == other._id
    
    def __hash__(self) -> int:
        if self._id is None:
            return hash(id(self))
        return hash(self._id)
    
    def __repr__(self) -> str:
        return (
            f"Transaction(id={self._id}, type={self._type}, "
            f"amount={self._amount}, date={self._date.date()})"
        )
    
    def __str__(self) -> str:
        sign = "+" if self.is_income() else "-"
        return f"{sign}{self._amount} - {self._description} ({self._date.date()})"



