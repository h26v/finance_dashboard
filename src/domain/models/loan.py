"""
Loan Entity - Rich Domain Model for loans
"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from ..value_objects import Money, InterestRate, LoanType, LoanStatus
from ..exceptions import (
    InvalidAmountError,
    InvalidDateRangeError,
    EmptyFieldError,
    LoanAlreadyPaidError
)


class Loan:
    """
    Loan Entity - Đại diện cho khoản vay/cho vay.
    
    Rich Domain Model với complex business logic.
    """
    
    def __init__(
        self,
        loan_id: Optional[int],
        loan_type: LoanType,
        person_name: str,
        principal_amount: Money,
        interest_rate: InterestRate,
        loan_date: datetime,
        due_date: datetime,
        status: LoanStatus,
        created_at: Optional[datetime] = None
    ):
        """
        Khởi tạo Loan
        
        Args:
            loan_id: ID của loan
            loan_type: Loại (vay/cho vay)
            person_name: Tên người vay/cho vay
            principal_amount: Số tiền gốc
            interest_rate: Lãi suất
            loan_date: Ngày vay
            due_date: Ngày đáo hạn
            status: Trạng thái
            created_at: Thời gian tạo
        """
        # Validation
        if not person_name or not person_name.strip():
            raise EmptyFieldError('person_name')
        
        if not principal_amount.is_positive():
            raise InvalidAmountError(principal_amount)
        
        if loan_date >= due_date:
            raise InvalidDateRangeError(loan_date, due_date)
        
        self._id = loan_id
        self._type = loan_type
        self._person_name = person_name.strip()
        self._principal_amount = principal_amount
        self._interest_rate = interest_rate
        self._loan_date = loan_date
        self._due_date = due_date
        self._status = status
        self._created_at = created_at or datetime.now()
        
        # Danh sách payments (sẽ được load từ repository)
        self._payments: List['LoanPayment'] = []
    
    # === Properties ===
    
    @property
    def id(self) -> Optional[int]:
        """Loan ID"""
        return self._id
    
    @property
    def loan_type(self) -> LoanType:
        """Loại khoản vay"""
        return self._type
    
    @property
    def person_name(self) -> str:
        """Tên người vay/cho vay"""
        return self._person_name
    
    @property
    def principal_amount(self) -> Money:
        """Số tiền gốc"""
        return self._principal_amount
    
    @property
    def interest_rate(self) -> InterestRate:
        """Lãi suất"""
        return self._interest_rate
    
    @property
    def loan_date(self) -> datetime:
        """Ngày vay"""
        return self._loan_date
    
    @property
    def due_date(self) -> datetime:
        """Ngày đáo hạn"""
        return self._due_date
    
    @property
    def status(self) -> LoanStatus:
        """Trạng thái"""
        return self._status
    
    @property
    def created_at(self) -> datetime:
        """Thời gian tạo"""
        return self._created_at
    
    @property
    def payments(self) -> List['LoanPayment']:
        """Danh sách thanh toán"""
        return self._payments.copy()  # Return copy để không modify trực tiếp
    
    # === Business Methods ===
    
    def calculate_interest_amount(self) -> Money:
        """
        Tính tiền lãi (Simple Interest).
        
        Formula: Interest = Principal × Rate × Time (years)
        
        Returns:
            Số tiền lãi
        """
        if self._interest_rate.is_zero():
            return Money.zero()

        # Tính số ngày và quy đổi sang năm (Decimal để giữ chính xác)
        days = (self._due_date - self._loan_date).days
        years = Decimal(days) / Decimal('365')

        # Tính lãi
        interest = self._principal_amount.multiply(
            self._interest_rate.as_decimal * years
        )

        return interest
    
    def calculate_total_with_interest(self) -> Money:
        """
        Tính tổng tiền phải trả (gốc + lãi).
        
        Returns:
            Tổng tiền
        """
        interest = self.calculate_interest_amount()
        return self._principal_amount.add(interest)
    
    def calculate_paid_amount(self) -> Money:
        """
        Tính tổng số tiền đã thanh toán.
        
        Returns:
            Tổng tiền đã trả
        """
        total = Money.zero()
        for payment in self._payments:
            total = total.add(payment.amount)
        return total
    
    def calculate_remaining_amount(self) -> Money:
        """
        Tính số tiền còn nợ.
        
        Returns:
            Số tiền còn lại
        """
        total = self.calculate_total_with_interest()
        paid = self.calculate_paid_amount()
        remaining = total.subtract(paid)
        
        # Không được âm
        if remaining.is_negative():
            return Money.zero()
        
        return remaining
    
    def get_progress_percentage(self) -> float:
        """
        Tính phần trăm đã thanh toán.
        
        Returns:
            Phần trăm (0-100)
        """
        total = self.calculate_total_with_interest()
        if total.is_zero():
            return 0.0
        
        paid = self.calculate_paid_amount()
        percentage = (paid.value / total.value) * 100
        
        return min(100.0, percentage)
    
    def is_fully_paid(self) -> bool:
        """Kiểm tra đã thanh toán hết chưa"""
        remaining = self.calculate_remaining_amount()
        return remaining.is_zero()
    
    def is_overdue(self) -> bool:
        """Kiểm tra có quá hạn không"""
        if self._status.is_paid():
            return False
        
        return datetime.now() > self._due_date
    
    def can_make_payment(self) -> bool:
        """Kiểm tra có thể thanh toán không"""
        return self._status.can_make_payment() and not self.is_fully_paid()
    
    def add_payment(self, payment: 'LoanPayment') -> None:
        """
        Thêm payment vào loan.
        
        Args:
            payment: Payment object
        """
        if not self.can_make_payment():
            raise LoanAlreadyPaidError(self._id)
        
        self._payments.append(payment)
        
        # Tự động cập nhật status nếu đã trả hết
        if self.is_fully_paid():
            self._status = LoanStatus.PAID
    
    def mark_as_paid(self) -> None:
        """Đánh dấu là đã thanh toán"""
        self._status = LoanStatus.PAID
    
    def mark_as_overdue(self) -> None:
        """Đánh dấu là quá hạn"""
        if self._status.is_active():
            self._status = LoanStatus.OVERDUE
    
    def update_status(self, new_status: LoanStatus) -> None:
        """Cập nhật trạng thái"""
        self._status = new_status
    
    def update_person_name(self, new_name: str) -> None:
        """Cập nhật tên người vay/cho vay"""
        if not new_name or not new_name.strip():
            raise EmptyFieldError('person_name')
        self._person_name = new_name.strip()
    
    # === Factory Methods ===
    
    @classmethod
    def create_loan(
        cls,
        person_name: str,
        principal_amount: Money,
        interest_rate: InterestRate,
        loan_date: datetime,
        due_date: datetime
    ) -> 'Loan':
        """Factory method tạo khoản vay (nợ người khác)"""
        return cls(
            loan_id=None,
            loan_type=LoanType.LOAN,
            person_name=person_name,
            principal_amount=principal_amount,
            interest_rate=interest_rate,
            loan_date=loan_date,
            due_date=due_date,
            status=LoanStatus.ACTIVE
        )
    
    @classmethod
    def create_lending(
        cls,
        person_name: str,
        principal_amount: Money,
        interest_rate: InterestRate,
        loan_date: datetime,
        due_date: datetime
    ) -> 'Loan':
        """Factory method tạo khoản cho vay (người khác nợ mình)"""
        return cls(
            loan_id=None,
            loan_type=LoanType.LENDING,
            person_name=person_name,
            principal_amount=principal_amount,
            interest_rate=interest_rate,
            loan_date=loan_date,
            due_date=due_date,
            status=LoanStatus.ACTIVE
        )
    
    # === Equality ===
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Loan):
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
            f"Loan(id={self._id}, type={self._type}, "
            f"person='{self._person_name}', amount={self._principal_amount})"
        )
    
    def __str__(self) -> str:
        return (
            f"{self._type} - {self._person_name}: "
            f"{self._principal_amount} @ {self._interest_rate}"
        )



