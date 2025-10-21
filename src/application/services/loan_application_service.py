"""
Loan Application Service - Use Cases cho Loan
"""
from typing import List, Optional
from datetime import datetime

from src.domain.repositories import ILoanRepository, IAccountRepository
from src.domain.models import Loan, LoanPayment
from src.domain.value_objects import Money, InterestRate, LoanType, LoanStatus
from src.domain.exceptions import LoanNotFoundError, AccountNotFoundError
from src.infrastructure.persistence.unit_of_work import UnitOfWork


class LoanApplicationService:
    """
    Application Service cho Loan.
    
    Responsibility: CHỈ orchestration - KHÔNG có business logic.
    """
    
    def __init__(
        self,
        loan_repo: ILoanRepository,
        account_repo: IAccountRepository,
        uow: UnitOfWork
    ):
        """
        Khởi tạo service với dependencies được inject.
        
        Args:
            loan_repo: Repository cho Loan
            account_repo: Repository cho Account
            uow: Unit of Work
        """
        self._loan_repo = loan_repo
        self._account_repo = account_repo
        self._uow = uow
    
    def get_all_loans(self) -> List[Loan]:
        """
        Use Case: Lấy tất cả loans.
        
        Returns:
            List các Loan
        """
        return self._loan_repo.find_all()
    
    def get_loan_by_id(self, loan_id: int) -> Optional[Loan]:
        """
        Use Case: Lấy loan theo ID.
        
        Returns:
            Loan hoặc None
        """
        return self._loan_repo.find_by_id(loan_id)
    
    def get_active_loans(self) -> List[Loan]:
        """
        Use Case: Lấy loans đang hoạt động.
        
        Returns:
            List active loans
        """
        return self._loan_repo.find_active_loans()
    
    def create_loan(
        self,
        loan_type: str,
        person_name: str,
        principal_amount: float,
        interest_rate: float,
        loan_date_str: str,
        due_date_str: str
    ) -> int:
        """
        Use Case: Tạo loan mới.
        
        Args:
            loan_type: Loại ('Loan' hoặc 'Lending')
            person_name: Tên người vay/cho vay
            principal_amount: Số tiền gốc
            interest_rate: Lãi suất (%)
            loan_date_str: Ngày vay
            due_date_str: Ngày đáo hạn
            
        Returns:
            ID của loan mới
        """
        with self._uow:
            # Parse dates
            loan_date = datetime.strptime(loan_date_str, '%Y-%m-%d')
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d')
            
            # Create domain objects
            loan_type_vo = LoanType.from_string(loan_type)
            money = Money(principal_amount)
            rate = InterestRate(interest_rate)
            
            # Create loan
            if loan_type_vo.is_loan():
                loan = Loan.create_loan(
                    person_name=person_name,
                    principal_amount=money,
                    interest_rate=rate,
                    loan_date=loan_date,
                    due_date=due_date
                )
            else:
                loan = Loan.create_lending(
                    person_name=person_name,
                    principal_amount=money,
                    interest_rate=rate,
                    loan_date=loan_date,
                    due_date=due_date
                )
            
            # Persist
            saved_loan = self._loan_repo.save(loan)
            
            # Commit
            self._uow.commit()
            
            return saved_loan.id
    
    def add_payment(
        self,
        loan_id: int,
        amount: float,
        payment_date_str: str,
        account_id: Optional[int] = None
    ) -> None:
        """
        Use Case: Thêm payment cho loan.
        
        Args:
            loan_id: ID của loan
            amount: Số tiền thanh toán
            payment_date_str: Ngày thanh toán
            account_id: ID tài khoản thanh toán (optional)
        """
        with self._uow:
            # Load loan
            loan = self._loan_repo.find_by_id(loan_id)
            if loan is None:
                raise LoanNotFoundError(loan_id)
            
            # Parse date
            payment_date = datetime.strptime(payment_date_str, '%Y-%m-%d')
            
            # Create payment
            money = Money(amount)
            payment = LoanPayment.create(
                loan_id=loan_id,
                amount=money,
                payment_date=payment_date,
                account_id=account_id
            )
            
            # Add to loan (domain logic)
            loan.add_payment(payment)
            
            # If account specified, withdraw from account
            if account_id:
                account = self._account_repo.find_by_id(account_id)
                if account:
                    account.withdraw(money)
                    self._account_repo.save(account)
            
            # Persist
            self._loan_repo.save_payment(payment)
            self._loan_repo.save(loan)
            
            # Commit
            self._uow.commit()
    
    def delete_loan(self, loan_id: int) -> None:
        """
        Use Case: Xóa loan.
        
        Args:
            loan_id: ID của loan cần xóa
        """
        with self._uow:
            loan = self._loan_repo.find_by_id(loan_id)
            if loan is None:
                raise LoanNotFoundError(loan_id)
            
            self._loan_repo.delete(loan)
            self._uow.commit()



