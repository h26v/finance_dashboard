"""
Loan Repository Interface
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from ..models import Loan, LoanPayment
from ..value_objects import LoanType, LoanStatus


class ILoanRepository(ABC):
    """
    Interface cho Loan Repository.
    """
    
    @abstractmethod
    def find_by_id(self, loan_id: int) -> Optional[Loan]:
        """Tìm loan theo ID"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Loan]:
        """Lấy tất cả loans"""
        pass
    
    @abstractmethod
    def find_by_type(self, loan_type: LoanType) -> List[Loan]:
        """
        Tìm loans theo loại.
        
        Args:
            loan_type: Loại loan (LOAN/LENDING)
            
        Returns:
            List loans
        """
        pass
    
    @abstractmethod
    def find_by_status(self, status: LoanStatus) -> List[Loan]:
        """
        Tìm loans theo trạng thái.
        
        Args:
            status: Trạng thái loan
            
        Returns:
            List loans
        """
        pass
    
    @abstractmethod
    def find_active_loans(self) -> List[Loan]:
        """
        Lấy danh sách loans đang hoạt động.
        
        Returns:
            List active loans
        """
        pass
    
    @abstractmethod
    def find_overdue_loans(self) -> List[Loan]:
        """
        Lấy danh sách loans quá hạn.
        
        Returns:
            List overdue loans
        """
        pass
    
    @abstractmethod
    def save(self, loan: Loan) -> Loan:
        """Lưu loan"""
        pass
    
    @abstractmethod
    def delete(self, loan: Loan) -> None:
        """Xóa loan"""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Đếm số lượng loans"""
        pass
    
    # Loan Payment methods
    
    @abstractmethod
    def find_payments_by_loan(self, loan_id: int) -> List[LoanPayment]:
        """
        Lấy danh sách payments của loan.
        
        Args:
            loan_id: ID của loan
            
        Returns:
            List payments
        """
        pass
    
    @abstractmethod
    def save_payment(self, payment: LoanPayment) -> LoanPayment:
        """
        Lưu payment.
        
        Args:
            payment: Payment cần lưu
            
        Returns:
            Payment đã persist
        """
        pass



