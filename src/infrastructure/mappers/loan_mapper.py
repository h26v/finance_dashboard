"""
Loan Mapper - Convert Domain Loan ↔ ORM LoanORM
"""
from src.domain.models import Loan, LoanPayment
from src.domain.value_objects import Money, InterestRate, LoanType, LoanStatus
from ..persistence.sqlalchemy_models import LoanORM, LoanPaymentORM


class LoanMapper:
    """Mapper cho Loan"""
    
    @staticmethod
    def to_domain(orm_loan: LoanORM, include_payments: bool = True) -> Loan:
        """
        Convert ORM → Domain
        
        Args:
            orm_loan: LoanORM instance
            include_payments: Có load payments không
            
        Returns:
            Loan domain model
        """
        if orm_loan is None:
            return None
        
        loan = Loan(
            loan_id=orm_loan.id,
            loan_type=LoanType.from_string(orm_loan.type),
            person_name=orm_loan.person_name,
            principal_amount=Money(orm_loan.principal_amount),
            interest_rate=InterestRate(orm_loan.interest_rate),
            loan_date=orm_loan.loan_date,
            due_date=orm_loan.due_date,
            status=LoanStatus.from_string(orm_loan.status),
            created_at=orm_loan.created_at
        )
        
        # Load payments nếu cần
        if include_payments and orm_loan.payments:
            for orm_payment in orm_loan.payments:
                payment = LoanPaymentMapper.to_domain(orm_payment)
                loan._payments.append(payment)
        
        return loan
    
    @staticmethod
    def to_orm(domain_loan: Loan) -> LoanORM:
        """Convert Domain → ORM"""
        orm_loan = LoanORM()
        
        if domain_loan.id is not None:
            orm_loan.id = domain_loan.id
        
        orm_loan.type = domain_loan.loan_type.value
        orm_loan.person_name = domain_loan.person_name
        orm_loan.principal_amount = domain_loan.principal_amount.value
        orm_loan.interest_rate = domain_loan.interest_rate.value
        orm_loan.loan_date = domain_loan.loan_date
        orm_loan.due_date = domain_loan.due_date
        orm_loan.status = domain_loan.status.value
        orm_loan.created_at = domain_loan.created_at
        
        return orm_loan
    
    @staticmethod
    def update_orm(domain_loan: Loan, orm_loan: LoanORM) -> None:
        """Update ORM from Domain"""
        orm_loan.type = domain_loan.loan_type.value
        orm_loan.person_name = domain_loan.person_name
        orm_loan.principal_amount = domain_loan.principal_amount.value
        orm_loan.interest_rate = domain_loan.interest_rate.value
        orm_loan.loan_date = domain_loan.loan_date
        orm_loan.due_date = domain_loan.due_date
        orm_loan.status = domain_loan.status.value


class LoanPaymentMapper:
    """Mapper cho LoanPayment"""
    
    @staticmethod
    def to_domain(orm_payment: LoanPaymentORM) -> LoanPayment:
        """Convert ORM → Domain"""
        if orm_payment is None:
            return None
        
        return LoanPayment(
            payment_id=orm_payment.id,
            loan_id=orm_payment.loan_id,
            amount=Money(orm_payment.amount),
            payment_date=orm_payment.payment_date,
            account_id=orm_payment.account_id,
            created_at=orm_payment.created_at
        )
    
    @staticmethod
    def to_orm(domain_payment: LoanPayment) -> LoanPaymentORM:
        """Convert Domain → ORM"""
        orm_payment = LoanPaymentORM()
        
        if domain_payment.id is not None:
            orm_payment.id = domain_payment.id
        
        orm_payment.loan_id = domain_payment.loan_id
        orm_payment.amount = domain_payment.amount.value
        orm_payment.payment_date = domain_payment.payment_date
        orm_payment.account_id = domain_payment.account_id
        orm_payment.created_at = domain_payment.created_at
        
        return orm_payment



