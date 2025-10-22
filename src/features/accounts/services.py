"""
TaiKhoan Services - Business logic cho quản lý tài khoản
"""
from src.models import db, Account, Transaction, Category
from flask import session
from src.features.base import BaseService, BaseValidator


class TaiKhoanService(BaseService):
    """Service class xử lý business logic cho TaiKhoan (Account)"""
    
    model = Account
    
    @classmethod
    def get_total_balance(cls):
        """Tính tổng số dư tất cả tài khoản"""
        from sqlalchemy import func
        uid = session.get('user_id')
        query = db.session.query(func.sum(Account.balance))
        if uid is not None:
            query = query.filter(Account.user_id == uid)
        else:
            return 0
        total = query.scalar()
        return total or 0
    
    @classmethod
    def create_account(cls, name, account_type, balance=0.0):
        """Tạo tài khoản mới"""
        # Validate
        errors = TaiKhoanValidator.validate(name=name, account_type=account_type, balance=balance)
        if errors:
            raise ValueError('; '.join(errors))
        uid = session.get('user_id')
        account = Account(name=name, type=account_type, balance=balance, user_id=uid)
        db.session.add(account)
        db.session.commit()
        return account
    
    @classmethod
    def update_account(cls, account_id, name, account_type, balance):
        """Cập nhật thông tin tài khoản"""
        # Validate
        errors = TaiKhoanValidator.validate(name=name, account_type=account_type, balance=balance)
        if errors:
            raise ValueError('; '.join(errors))
        
        account = cls.get_by_id(account_id)
        account.name = name
        account.type = account_type
        account.balance = balance
        db.session.commit()
        return account
    
    @classmethod
    def delete_account(cls, account_id):
        """Xóa tài khoản (chỉ xóa nếu không có giao dịch)"""
        account = cls.get_by_id(account_id)
        
        if account.transactions:
            raise ValueError('Không thể xóa tài khoản có giao dịch')
        
        db.session.delete(account)
        db.session.commit()
        return True
    
    @classmethod
    def transfer_money(cls, from_account_id, to_account_id, amount, description='Chuyển tiền nội bộ'):
        """
        Chuyển tiền giữa các tài khoản
        Returns: Tuple (from_account, to_account)
        """
        if from_account_id == to_account_id:
            raise ValueError('Không thể chuyển đến cùng một tài khoản')
        
        from_account = cls.get_by_id(from_account_id)
        to_account = cls.get_by_id(to_account_id)
        
        if from_account.balance < amount:
            raise ValueError('Số dư không đủ')
        
        # Cập nhật số dư
        from_account.balance -= amount
        to_account.balance += amount
        
        # Lấy hoặc tạo category Transfer
        transfer_category = Category.query.filter_by(name='Transfer').first()
        if not transfer_category:
            transfer_category = Category(name='Transfer', type='Expense')
            db.session.add(transfer_category)
            db.session.flush()
        
        # Tạo 2 giao dịch
        uid = session.get('user_id')
        transaction_out = Transaction(
            type='Expense',
            amount=amount,
            description=f"Chuyển đến {to_account.name}: {description}",
            account_id=from_account_id,
            category_id=transfer_category.id,
            user_id=uid
        )
        
        transaction_in = Transaction(
            type='Income',
            amount=amount,
            description=f"Chuyển từ {from_account.name}: {description}",
            account_id=to_account_id,
            category_id=transfer_category.id,
            user_id=uid
        )
        
        db.session.add_all([transaction_out, transaction_in])
        db.session.commit()
        
        return from_account, to_account


class TaiKhoanValidator(BaseValidator):
    """Validator class cho TaiKhoan data"""
    
    @staticmethod
    def validate(name=None, account_type=None, balance=None):
        """Validate dữ liệu tài khoản"""
        errors = []
        
        if name is not None:
            if TaiKhoanValidator.is_empty(name):
                errors.append('Tên tài khoản không được rỗng')
        
        if account_type is not None:
            if TaiKhoanValidator.is_empty(account_type):
                errors.append('Loại tài khoản không được rỗng')
        
        if balance is not None:
            if not TaiKhoanValidator.is_non_negative(balance):
                errors.append('Số dư không được âm')
        
        return errors
