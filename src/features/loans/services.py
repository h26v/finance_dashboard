"""
KhoanNo Services - Business logic cho quản lý khoản vay/cho vay
"""
from src.models import db, Loan, LoanPayment
from flask import session
from src.features.base import BaseService, BaseValidator
from datetime import datetime


class KhoanNoService(BaseService):
    """Service class xử lý business logic cho KhoanNo (Loan)"""
    
    model = Loan
    
    @classmethod
    def get_by_type(cls, loan_type):
        """Lấy danh sách khoản nợ theo loại"""
        uid = session.get('user_id')
        query = Loan.query.filter(Loan.type == loan_type)
        if uid is not None:
            query = query.filter(Loan.user_id == uid)
        else:
            return []
        return query.all()
    
    @classmethod
    def get_active_loans(cls):
        """Lấy danh sách khoản nợ đang hoạt động"""
        uid = session.get('user_id')
        query = Loan.query.filter(Loan.status == 'Active')
        if uid is not None:
            query = query.filter(Loan.user_id == uid)
        else:
            return []
        return query.all()
    
    @classmethod
    def create_loan(cls, loan_type, person_name, principal_amount, 
                   interest_rate, loan_date, due_date):
        """Tạo khoản vay/cho vay mới"""
        # Validate
        errors = KhoanNoValidator.validate(
            loan_type=loan_type,
            person_name=person_name,
            principal_amount=principal_amount,
            interest_rate=interest_rate,
            loan_date=loan_date,
            due_date=due_date
        )
        if errors:
            raise ValueError('; '.join(errors))
        
        loan = Loan(
            type=loan_type,
            person_name=person_name,
            principal_amount=principal_amount,
            interest_rate=interest_rate,
            loan_date=loan_date,
            due_date=due_date,
            status='Active',
            user_id=session.get('user_id')
        )
        
        db.session.add(loan)
        db.session.commit()
        return loan
    
    @classmethod
    def update_loan(cls, loan_id, loan_type, person_name, principal_amount,
                   interest_rate, loan_date, due_date, status):
        """Cập nhật thông tin khoản nợ"""
        # Validate
        errors = KhoanNoValidator.validate(
            loan_type=loan_type,
            person_name=person_name,
            principal_amount=principal_amount,
            interest_rate=interest_rate,
            loan_date=loan_date,
            due_date=due_date
        )
        if errors:
            raise ValueError('; '.join(errors))
        
        loan = cls.get_by_id(loan_id)
        loan.type = loan_type
        loan.person_name = person_name
        loan.principal_amount = principal_amount
        loan.interest_rate = interest_rate
        loan.loan_date = loan_date
        loan.due_date = due_date
        loan.status = status
        
        db.session.commit()
        return loan
    
    @classmethod
    def get_loan_details(cls, loan_id):
        """Lấy chi tiết khoản nợ bao gồm tính toán"""
        loan = cls.get_by_id(loan_id)
        
        # Refresh để đảm bảo lấy dữ liệu mới nhất từ database
        db.session.refresh(loan)
        
        total_with_interest = loan.calculate_total_with_interest()
        remaining = loan.calculate_remaining_amount()
        paid = total_with_interest - remaining
        
        return {
            'loan': loan,
            'total_with_interest': total_with_interest,
            'paid_amount': paid,
            'remaining_amount': remaining,
            'progress_percentage': (paid / total_with_interest * 100) if total_with_interest > 0 else 0
        }


class ThanhToanKhoanNoService(BaseService):
    """Service class xử lý thanh toán khoản nợ"""
    
    model = LoanPayment
    
    @classmethod
    def add_payment(cls, loan_id, amount, payment_date, account_id=None):
        """Thêm thanh toán cho khoản nợ"""
        # Validate
        if amount <= 0:
            raise ValueError('Số tiền thanh toán phải lớn hơn 0')
        
        uid = session.get('user_id')
        loan = Loan.query.filter(Loan.id == loan_id, Loan.user_id == uid).first_or_404()
        remaining = loan.calculate_remaining_amount()
        
        
        if abs(amount - remaining) < 0.5:
            amount = remaining
        if amount > remaining:
            raise ValueError(f'Số tiền thanh toán vượt quá số nợ còn lại ({remaining:,.0f})')
        
        
        payment = LoanPayment(
            loan_id=loan_id,
            amount=amount,
            payment_date=payment_date,
            account_id=account_id,
            user_id=uid
        )
        
        db.session.add(payment)
        
        # Cập nhật trạng thái nếu đã trả hết
        if abs(amount - remaining) < 0.5:
            loan.status = 'Paid'
        
        db.session.commit()
        return payment
    
    @classmethod
    def get_payments_by_loan(cls, loan_id):
        """Lấy danh sách thanh toán của một khoản nợ"""
        uid = session.get('user_id')
        return LoanPayment.query.filter(LoanPayment.loan_id == loan_id, LoanPayment.user_id == uid).order_by(LoanPayment.payment_date.desc()).all()


class KhoanNoValidator(BaseValidator):
    """Validator class cho KhoanNo data"""
    
    @staticmethod
    def validate(loan_type=None, person_name=None, principal_amount=None,
                interest_rate=None, loan_date=None, due_date=None):
        """Validate dữ liệu khoản nợ"""
        errors = []
        
        if loan_type is not None:
            if loan_type not in ['Loan', 'Lending']:
                errors.append('Loại khoản nợ không hợp lệ')
        
        if person_name is not None:
            if KhoanNoValidator.is_empty(person_name):
                errors.append('Tên người vay/cho vay không được rỗng')
        
        if principal_amount is not None:
            if not KhoanNoValidator.is_positive(principal_amount):
                errors.append('Số tiền gốc phải lớn hơn 0')
        
        if interest_rate is not None:
            if not KhoanNoValidator.is_non_negative(interest_rate):
                errors.append('Lãi suất không được âm')
        
        if loan_date and due_date:
            if loan_date >= due_date:
                errors.append('Ngày đáo hạn phải sau ngày vay')
        
        return errors
