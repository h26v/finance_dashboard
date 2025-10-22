"""
SQLAlchemy ORM Models - Infrastructure Layer

QUAN TRỌNG: Đây KHÔNG phải Domain Models!
Đây là ORM models (database schema) - chỉ cho persistence.

Mappers sẽ convert giữa Domain Models ↔ ORM Models.
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class AccountORM(db.Model):
    """ORM Model cho Account table"""
    __tablename__ = 'account'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    balance = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    
    # Relationships
    transactions = db.relationship('TransactionORM', backref='account', lazy=True)
    
    def __repr__(self):
        return f'<AccountORM {self.id}: {self.name}>'


class CategoryORM(db.Model):
    """ORM Model cho Category table"""
    __tablename__ = 'category'
    
    id = db.Column(db.Integer, primary_key=True)
    # Không unique toàn cục để tránh xung đột giữa người dùng
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'Income' or 'Expense'
    
    # Relationships
    transactions = db.relationship('TransactionORM', backref='category', lazy=True)
    
    def __repr__(self):
        return f'<CategoryORM {self.id}: {self.name}>'


class TransactionORM(db.Model):
    """ORM Model cho Transaction table"""
    __tablename__ = 'transaction'
    
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)  # 'Income', 'Expense', 'Transfer'
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    description = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    
    # Foreign Keys
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    
    # Note: Relationships 'account' và 'category' được tạo tự động 
    # qua backref từ AccountORM và CategoryORM
    
    def __repr__(self):
        return f'<TransactionORM {self.id}: {self.type} {self.amount}>'


class LoanORM(db.Model):
    """ORM Model cho Loan table"""
    __tablename__ = 'loan'
    
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)  # 'Loan' or 'Lending'
    person_name = db.Column(db.String(100), nullable=False)
    principal_amount = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, nullable=False, default=0.0)
    loan_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Active')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    
    # Relationships
    payments = db.relationship(
        'LoanPaymentORM',
        backref='loan',
        lazy=True,
        cascade='all, delete-orphan'
    )
    
    def __repr__(self):
        return f'<LoanORM {self.id}: {self.type} - {self.person_name}>'


class LoanPaymentORM(db.Model):
    """ORM Model cho LoanPayment table"""
    __tablename__ = 'loan_payment'
    
    id = db.Column(db.Integer, primary_key=True)
    loan_id = db.Column(db.Integer, db.ForeignKey('loan.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    
    def __repr__(self):
        return f'<LoanPaymentORM {self.id}: {self.amount}>'


class SavingsGoalORM(db.Model):
    """ORM Model cho SavingsGoal table (future feature)"""
    __tablename__ = 'savings_goal'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, nullable=False, default=0.0)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    target_date = db.Column(db.DateTime, nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Active')
    user_id = db.Column(db.Integer, nullable=True, index=True)
    
    def __repr__(self):
        return f'<SavingsGoalORM {self.id}: {self.name}>'



