"""
Dashboard Services - Business logic cho dashboard và báo cáo
"""
from src.models import db, Account, Transaction, Category, Loan
from flask import session
from src.features.base import BaseService
from sqlalchemy import func, desc, extract
from datetime import datetime


class DashboardService(BaseService):
    """Service class xử lý business logic cho Dashboard"""
    
    @classmethod
    def get_summary_stats(cls):
        """Lấy các số liệu tổng quan"""
        # Tổng số dư
        uid = session.get('user_id')
        if uid is None:
            return {
                'total_balance': 0,
                'income_this_month': 0,
                'expenses_this_month': 0,
                'net_this_month': 0
            }
        total_balance = db.session.query(func.sum(Account.balance)).filter(Account.user_id == uid).scalar() or 0
        
        # Thu nhập và chi tiêu tháng này
        first_day_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        income_this_month = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Income',
            Transaction.user_id == uid,
            Transaction.date >= first_day_of_month
        ).scalar() or 0
        
        expenses_this_month = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Expense',
            Transaction.user_id == uid,
            Transaction.date >= first_day_of_month
        ).scalar() or 0
        
        return {
            'total_balance': total_balance,
            'income_this_month': income_this_month,
            'expenses_this_month': expenses_this_month,
            'net_this_month': income_this_month - expenses_this_month
        }
    
    @classmethod
    def get_income_vs_expenses_chart_data(cls, months=6):
        """Lấy dữ liệu cho biểu đồ thu chi theo tháng"""
        uid = session.get('user_id')
        if uid is None:
            return {'labels': [], 'income': [], 'expenses': []}
        data = {
            'labels': [],
            'income': [],
            'expenses': []
        }
        
        current_date = datetime.now()
        for i in range(months - 1, -1, -1):
            # Tính tháng
            target_month = current_date.month - i
            target_year = current_date.year
            
            while target_month <= 0:
                target_month += 12
                target_year -= 1
            
            # Thu nhập
            monthly_income = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.type == 'Income',
                Transaction.user_id == uid,
                extract('year', Transaction.date) == target_year,
                extract('month', Transaction.date) == target_month
            ).scalar() or 0
            
            # Chi tiêu
            monthly_expenses = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.type == 'Expense',
                Transaction.user_id == uid,
                extract('year', Transaction.date) == target_year,
                extract('month', Transaction.date) == target_month
            ).scalar() or 0
            
            # Label
            month_date = datetime(target_year, target_month, 1)
            data['labels'].append(month_date.strftime('%b %Y'))
            data['income'].append(float(monthly_income))
            data['expenses'].append(float(monthly_expenses))
        
        return data
    
    @classmethod
    def get_expense_categories_chart_data(cls):
        """Lấy dữ liệu cho biểu đồ chi tiêu theo danh mục"""
        first_day_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        uid = session.get('user_id')
        if uid is None:
            return {'labels': [], 'data': []}
        
        expense_categories = db.session.query(
            Category.name,
            func.sum(Transaction.amount).label('total')
        ).join(Transaction).filter(
            Transaction.type == 'Expense',
            Transaction.user_id == uid,
            Transaction.date >= first_day_of_month
        ).group_by(Category.name).order_by(desc('total')).all()
        
        return {
            'labels': [c.name for c in expense_categories],
            'data': [float(c.total) for c in expense_categories]
        }
    
    @classmethod
    def get_recent_transactions(cls, limit=5):
        """Lấy giao dịch gần đây"""
        uid = session.get('user_id')
        if uid is None:
            return []
        return Transaction.query.filter(Transaction.user_id == uid).order_by(Transaction.date.desc()).limit(limit).all()


class ReportService(BaseService):
    """Service class xử lý business logic cho Reports"""
    
    @classmethod
    def get_monthly_report(cls):
        """Lấy báo cáo tháng"""
        first_day_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        uid = session.get('user_id')
        
        # Thu chi tháng này
        monthly_income = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Income',
            Transaction.user_id == uid,
            Transaction.date >= first_day_of_month
        ).scalar() or 0
        
        monthly_expenses = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Expense',
            Transaction.user_id == uid,
            Transaction.date >= first_day_of_month
        ).scalar() or 0
        
        # Top danh mục chi tiêu
        top_categories = db.session.query(
            Category.name,
            func.sum(Transaction.amount).label('total')
        ).join(Transaction).filter(
            Transaction.type == 'Expense',
            Transaction.user_id == uid,
            Transaction.date >= first_day_of_month
        ).group_by(Category.name).order_by(desc('total')).limit(5).all()
        
        return {
            'monthly_income': monthly_income,
            'monthly_expenses': monthly_expenses,
            'net_income': monthly_income - monthly_expenses,
            'top_categories': top_categories
        }
    
    @classmethod
    def get_accounts_overview(cls):
        """Lấy tổng quan tài khoản"""
        uid = session.get('user_id')
        if uid is None:
            return {'accounts': [], 'total_balance': 0, 'account_count': 0}
        accounts = Account.query.filter(Account.user_id == uid).all()
        total_balance = db.session.query(func.sum(Account.balance)).filter(Account.user_id == uid).scalar() or 0
        
        return {
            'accounts': accounts,
            'total_balance': total_balance,
            'account_count': len(accounts)
        }
    
    @classmethod
    def get_loans_overview(cls):
        """Lấy tổng quan khoản nợ"""
        uid = session.get('user_id')
        if uid is None:
            return {'active_loans': [], 'loan_count': 0, 'total_loan_amount': 0, 'total_remaining': 0}
        active_loans = Loan.query.filter(Loan.status == 'Active', Loan.user_id == uid).all()
        
        total_loan_amount = sum(loan.calculate_total_with_interest() for loan in active_loans)
        total_remaining = sum(loan.calculate_remaining_amount() for loan in active_loans)
        
        return {
            'active_loans': active_loans,
            'loan_count': len(active_loans),
            'total_loan_amount': total_loan_amount,
            'total_remaining': total_remaining
        }
