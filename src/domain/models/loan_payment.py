"""
LoanPayment Entity - Payment records for loans
"""
from typing import Optional
from datetime import datetime
from ..value_objects import Money
from ..exceptions import InvalidAmountError


class LoanPayment:
    """
    LoanPayment Entity - Thanh toán khoản nợ.
    
    Immutable sau khi tạo (audit trail).
    """
    
    def __init__(
        self,
        payment_id: Optional[int],
        loan_id: int,
        amount: Money,
        payment_date: datetime,
        account_id: Optional[int] = None,
        created_at: Optional[datetime] = None
    ):
        """
        Khởi tạo LoanPayment
        
        Args:
            payment_id: ID của payment
            loan_id: ID khoản vay
            amount: Số tiền thanh toán
            payment_date: Ngày thanh toán
            account_id: ID tài khoản thanh toán (optional)
            created_at: Thời gian tạo
        """
        # Validation
        if not amount.is_positive():
            raise InvalidAmountError(amount)
        
        self._id = payment_id
        self._loan_id = loan_id
        self._amount = amount
        self._payment_date = payment_date
        self._account_id = account_id
        self._created_at = created_at or datetime.now()
    
    # === Properties ===
    
    @property
    def id(self) -> Optional[int]:
        """Payment ID"""
        return self._id
    
    @property
    def loan_id(self) -> int:
        """Loan ID"""
        return self._loan_id
    
    @property
    def amount(self) -> Money:
        """Số tiền thanh toán"""
        return self._amount
    
    @property
    def payment_date(self) -> datetime:
        """Ngày thanh toán"""
        return self._payment_date
    
    @property
    def account_id(self) -> Optional[int]:
        """Account ID (nếu có)"""
        return self._account_id
    
    @property
    def created_at(self) -> datetime:
        """Thời gian tạo"""
        return self._created_at
    
    # === Factory Method ===
    
    @classmethod
    def create(
        cls,
        loan_id: int,
        amount: Money,
        payment_date: datetime,
        account_id: Optional[int] = None
    ) -> 'LoanPayment':
        """Factory method tạo LoanPayment mới"""
        return cls(
            payment_id=None,
            loan_id=loan_id,
            amount=amount,
            payment_date=payment_date,
            account_id=account_id
        )
    
    # === Equality ===
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, LoanPayment):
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
            f"LoanPayment(id={self._id}, loan_id={self._loan_id}, "
            f"amount={self._amount}, date={self._payment_date.date()})"
        )
    
    def __str__(self) -> str:
        return f"Payment {self._amount} on {self._payment_date.date()}"



