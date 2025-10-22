from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# Sử dụng mô hình OOP để định nghĩa các đối tượng
# Mỗi class tương ứng với một bảng trong database

class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False) # e.g., 'Bank', 'Cash', 'E-Wallet'
    balance = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    transactions = db.relationship('Transaction', backref='account', lazy=True)

    def __repr__(self):
        return f'<Account {self.name}>'

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # Lưu ý: KHÔNG unique toàn cục để tránh xung đột giữa người dùng
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(10), nullable=False) # 'Income' or 'Expense'

    def __repr__(self):
        return f'<Category {self.name}>'

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)  # 'Income' or 'Expense'
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    description = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    category = db.relationship('Category', backref=db.backref('transactions', lazy=True))

    def __repr__(self):
        return f'<Transaction {self.id} - {self.amount}>'

class Loan(db.Model):
    """KhoanNo - Quản lý khoản vay và cho vay"""
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False) # 'Loan' (vay) or 'Lending' (cho vay)
    person_name = db.Column(db.String(100), nullable=False) # Người cho vay/Người vay
    principal_amount = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, nullable=False, default=0.0)
    loan_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Active') # 'Active', 'Paid'
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    
    # Relationship với LoanPayment
    payments = db.relationship('LoanPayment', backref='loan', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<{self.type} from/to {self.person_name}>'
    
    def calculate_total_with_interest(self):
        """Tính tổng tiền phải trả bao gồm lãi"""
        # Tính lãi đơn giản
        days = (self.due_date - self.loan_date).days
        years = days / 365.0
        interest = self.principal_amount * (self.interest_rate / 100) * years
        return self.principal_amount + interest
    
    def calculate_remaining_amount(self):
        """Tính số tiền còn nợ"""
        total = self.calculate_total_with_interest()
        paid = sum(payment.amount for payment in self.payments)
        return max(0, total - paid)


class LoanPayment(db.Model):
    """ThanhToanKhoanNo - Lịch sử thanh toán khoản nợ"""
    id = db.Column(db.Integer, primary_key=True)
    loan_id = db.Column(db.Integer, db.ForeignKey('loan.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=True)  # Tài khoản thanh toán
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    
    def __repr__(self):
        return f'<LoanPayment {self.id} - {self.amount}>'


class SavingsGoal(db.Model):
    """MucTieuTietKiem - Mục tiêu tiết kiệm"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, nullable=False, default=0.0)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    target_date = db.Column(db.DateTime, nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Active')  # 'Active', 'Completed', 'Cancelled'
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    
    def __repr__(self):
        return f'<SavingsGoal {self.name}>'
    
    def get_progress_percentage(self):
        """Tính phần trăm hoàn thành"""
        if self.target_amount == 0:
            return 0
        return min(100, (self.current_amount / self.target_amount) * 100)


class User(db.Model):
    """Người dùng hệ thống"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Quan hệ thuận tiện (không bắt buộc)
    accounts = db.relationship('Account', backref='owner', lazy=True)
    transactions = db.relationship('Transaction', backref='owner', lazy=True)
    loans = db.relationship('Loan', backref='owner', lazy=True)
    loan_payments = db.relationship('LoanPayment', backref='owner', lazy=True)
    savings_goals = db.relationship('SavingsGoal', backref='owner', lazy=True)

    def __repr__(self):
        return f'<User {self.email}>'

    def set_password(self, password: str) -> None:
        """Hash và lưu mật khẩu người dùng"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Kiểm tra mật khẩu với hash đã lưu"""
        return check_password_hash(self.password_hash, password)