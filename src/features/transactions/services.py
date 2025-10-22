"""
GiaoDich Services - Business logic cho quản lý giao dịch
"""
from src.models import db, Transaction, Category, Account
from flask import session
from src.features.base import BaseService, BaseValidator
from datetime import datetime


class GiaoDichService(BaseService):
    """Service class xử lý business logic cho GiaoDich (Transaction)"""
    
    model = Transaction
    
    @classmethod
    def get_with_filters(cls, page=1, per_page=20, account_filter=None, 
                        category_filter=None, type_filter=None):
        """Lấy danh sách giao dịch với filtering và pagination"""
        uid = session.get('user_id')
        query = Transaction.query
        if uid is not None:
            query = query.filter(Transaction.user_id == uid)
        else:
            # Chưa đăng nhập → trả rỗng
            return Transaction.query.filter(False)
        
        if account_filter:
            query = query.filter(Transaction.account_id == account_filter)
        if category_filter:
            query = query.filter(Transaction.category_id == category_filter)
        if type_filter:
            query = query.filter(Transaction.type == type_filter)
        
        return query.order_by(Transaction.date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
    
    @classmethod
    def create_transaction(cls, transaction_type, amount, description, 
                          account_id, category_id, date):
        """Tạo giao dịch mới và cập nhật số dư tài khoản"""
        # Validate
        errors = GiaoDichValidator.validate(
            transaction_type=transaction_type, 
            amount=amount, 
            account_id=account_id,
            category_id=category_id,
            date=date
        )
        if errors:
            raise ValueError('; '.join(errors))
        
        # Lấy tài khoản
        uid = session.get('user_id')
        account = Account.query.filter(Account.id == account_id, Account.user_id == uid).first_or_404()
        
        # Cập nhật số dư
        if transaction_type == 'Income':
            account.balance += amount
        else:  # Expense
            if account.balance < amount:
                raise ValueError('Số dư không đủ')
            account.balance -= amount
        
        # Tạo transaction
        transaction = Transaction(
            type=transaction_type,
            amount=amount,
            description=description,
            account_id=account_id,
            category_id=category_id,
            date=date,
            user_id=uid
        )
        
        db.session.add(transaction)
        db.session.commit()
        return transaction
    
    @classmethod
    def update_transaction(cls, transaction_id, transaction_type, amount, 
                          description, account_id, category_id, date):
        """Cập nhật giao dịch và điều chỉnh số dư tài khoản"""
        # Validate
        errors = GiaoDichValidator.validate(
            transaction_type=transaction_type,
            amount=amount,
            account_id=account_id,
            category_id=category_id,
            date=date
        )
        if errors:
            raise ValueError('; '.join(errors))
        
        transaction = cls.get_by_id(transaction_id)
        
        # Lưu giá trị cũ
        old_amount = transaction.amount
        old_type = transaction.type
        old_account_id = transaction.account_id
        
        # Hoàn tác hiệu ứng cũ
        uid = session.get('user_id')
        old_account = Account.query.filter(Account.id == old_account_id, Account.user_id == uid).first_or_404()
        if old_type == 'Income':
            old_account.balance -= old_amount
        else:
            old_account.balance += old_amount
        
        # Áp dụng hiệu ứng mới
        new_account = Account.query.filter(Account.id == account_id, Account.user_id == uid).first_or_404()
        if transaction_type == 'Income':
            new_account.balance += amount
        else:
            if new_account.balance < amount:
                raise ValueError('Số dư không đủ')
            new_account.balance -= amount
        
        # Cập nhật transaction
        transaction.type = transaction_type
        transaction.amount = amount
        transaction.description = description
        transaction.account_id = account_id
        transaction.category_id = category_id
        transaction.date = date
        
        db.session.commit()
        return transaction
    
    @classmethod
    def delete_transaction(cls, transaction_id):
        """Xóa giao dịch và hoàn tác hiệu ứng lên số dư"""
        transaction = cls.get_by_id(transaction_id)
        
        # Hoàn tác hiệu ứng
        account = Account.query.get(transaction.account_id)
        if transaction.type == 'Income':
            account.balance -= transaction.amount
        else:
            account.balance += transaction.amount
        
        db.session.delete(transaction)
        db.session.commit()
        return True
    
    @classmethod
    def get_recent_transactions(cls, limit=5):
        """Lấy giao dịch gần đây"""
        uid = session.get('user_id')
        query = Transaction.query
        if uid is not None:
            query = query.filter(Transaction.user_id == uid)
        else:
            return []
        return query.order_by(Transaction.date.desc()).limit(limit).all()


class DanhMucService(BaseService):
    """Service class xử lý business logic cho DanhMuc (Category)"""
    
    model = Category
    
    @classmethod
    def get_expense_categories_summary(cls, start_date=None):
        """Lấy tổng chi tiêu theo danh mục"""
        from sqlalchemy import func, desc
        
        uid = session.get('user_id')
        query = db.session.query(
            Category.name,
            func.sum(Transaction.amount).label('total')
        ).join(Transaction).filter(Transaction.type == 'Expense')
        if uid is not None:
            query = query.filter(Transaction.user_id == uid)
        else:
            return []
        
        if start_date:
            query = query.filter(Transaction.date >= start_date)
        
        return query.group_by(Category.name).order_by(desc('total')).all()


class GiaoDichValidator(BaseValidator):
    """Validator class cho GiaoDich data"""
    
    @staticmethod
    def validate(transaction_type=None, amount=None, account_id=None, 
                category_id=None, date=None):
        """Validate dữ liệu giao dịch"""
        errors = []
        
        if transaction_type is not None:
            if transaction_type not in ['Income', 'Expense']:
                errors.append('Loại giao dịch không hợp lệ')
        
        if amount is not None:
            if not GiaoDichValidator.is_positive(amount):
                errors.append('Số tiền phải lớn hơn 0')
        
        if account_id is not None:
            if not account_id:
                errors.append('Vui lòng chọn tài khoản')
        
        if category_id is not None:
            if not category_id:
                errors.append('Vui lòng chọn danh mục')
        
        if date is not None:
            if not date:
                errors.append('Vui lòng chọn ngày giao dịch')
        
        return errors
