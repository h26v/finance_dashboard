"""
Loan Status Value Object - Enum representing loan status
"""
from enum import Enum


class LoanStatus(Enum):
    """
    Enum đại diện cho trạng thái khoản vay.
    """
    
    ACTIVE = "Active"      # Đang hoạt động
    PAID = "Paid"          # Đã thanh toán hết
    OVERDUE = "Overdue"    # Quá hạn
    CANCELLED = "Cancelled"  # Đã hủy
    
    @classmethod
    def from_string(cls, status_str: str) -> 'LoanStatus':
        """Tạo LoanStatus từ string"""
        for status in cls:
            if status.value.lower() == status_str.lower():
                return status
        raise ValueError(f"Invalid loan status: {status_str}")
    
    def __str__(self) -> str:
        return self.value
    
    def __repr__(self) -> str:
        return f"LoanStatus.{self.name}"
    
    def is_active(self) -> bool:
        """Kiểm tra có đang hoạt động không"""
        return self == LoanStatus.ACTIVE
    
    def is_paid(self) -> bool:
        """Kiểm tra đã thanh toán chưa"""
        return self == LoanStatus.PAID
    
    def is_overdue(self) -> bool:
        """Kiểm tra có quá hạn không"""
        return self == LoanStatus.OVERDUE
    
    def can_make_payment(self) -> bool:
        """Kiểm tra có thể thanh toán không"""
        return self in [LoanStatus.ACTIVE, LoanStatus.OVERDUE]



