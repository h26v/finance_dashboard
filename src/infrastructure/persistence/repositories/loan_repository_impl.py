"""
Loan Repository Implementation
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session

from src.domain.repositories import ILoanRepository
from src.domain.models import Loan, LoanPayment
from src.domain.value_objects import LoanType, LoanStatus
from src.domain.exceptions import LoanNotFoundError

from ..sqlalchemy_models import LoanORM, LoanPaymentORM
from ...mappers import LoanMapper, LoanPaymentMapper


class LoanRepositoryImpl(ILoanRepository):
    """Implementation của ILoanRepository"""
    
    def __init__(self, session: Session):
        self._session = session
        self._loan_mapper = LoanMapper
        self._payment_mapper = LoanPaymentMapper
    
    def find_by_id(self, loan_id: int) -> Optional[Loan]:
        orm = self._session.query(LoanORM).filter_by(id=loan_id).first()
        return self._loan_mapper.to_domain(orm, include_payments=True) if orm else None
    
    def find_all(self) -> List[Loan]:
        orms = self._session.query(LoanORM).all()
        return [self._loan_mapper.to_domain(orm, include_payments=True) for orm in orms]
    
    def find_by_type(self, loan_type: LoanType) -> List[Loan]:
        orms = self._session.query(LoanORM).filter_by(type=loan_type.value).all()
        return [self._loan_mapper.to_domain(orm, include_payments=True) for orm in orms]
    
    def find_by_status(self, status: LoanStatus) -> List[Loan]:
        orms = self._session.query(LoanORM).filter_by(status=status.value).all()
        return [self._loan_mapper.to_domain(orm, include_payments=True) for orm in orms]
    
    def find_active_loans(self) -> List[Loan]:
        return self.find_by_status(LoanStatus.ACTIVE)
    
    def find_overdue_loans(self) -> List[Loan]:
        orms = self._session.query(LoanORM).filter(
            LoanORM.status == LoanStatus.ACTIVE.value,
            LoanORM.due_date < datetime.now()
        ).all()
        return [self._loan_mapper.to_domain(orm, include_payments=True) for orm in orms]
    
    def save(self, loan: Loan) -> Loan:
        if loan.id is None:
            orm = self._loan_mapper.to_orm(loan)
            self._session.add(orm)
            self._session.flush()
            return self._loan_mapper.to_domain(orm, include_payments=False)
        else:
            orm = self._session.query(LoanORM).filter_by(id=loan.id).first()
            if orm is None:
                raise LoanNotFoundError(loan.id)
            self._loan_mapper.update_orm(loan, orm)
            self._session.flush()
            return self._loan_mapper.to_domain(orm, include_payments=True)
    
    def delete(self, loan: Loan) -> None:
        if loan.id:
            orm = self._session.query(LoanORM).filter_by(id=loan.id).first()
            if orm:
                self._session.delete(orm)
                self._session.flush()
    
    def count(self) -> int:
        return self._session.query(LoanORM).count()
    
    # Payment methods
    
    def find_payments_by_loan(self, loan_id: int) -> List[LoanPayment]:
        orms = self._session.query(LoanPaymentORM).filter_by(
            loan_id=loan_id
        ).order_by(LoanPaymentORM.payment_date.desc()).all()
        return [self._payment_mapper.to_domain(orm) for orm in orms]
    
    def save_payment(self, payment: LoanPayment) -> LoanPayment:
        if payment.id is None:
            orm = self._payment_mapper.to_orm(payment)
            self._session.add(orm)
            self._session.flush()
            return self._payment_mapper.to_domain(orm)
        else:
            # Payments are usually immutable, but just in case
            orm = self._session.query(LoanPaymentORM).filter_by(id=payment.id).first()
            if orm is None:
                raise ValueError(f"Payment {payment.id} not found")
            # No update for payments - they're immutable
            return self._payment_mapper.to_domain(orm)

