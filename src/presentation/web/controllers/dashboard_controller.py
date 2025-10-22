"""
Dashboard Controller
"""
from flask import render_template, flash, redirect, url_for, current_app, session
from src.application.services import DashboardApplicationService
from src.models import db, Transaction, Category
from datetime import datetime, timedelta
from sqlalchemy import func


class DashboardController:
    """Controller cho Dashboard"""
    
    def __init__(self, dashboard_service: DashboardApplicationService):
        self._dashboard_service = dashboard_service
    
    def index(self):
        """
        GET / - Dashboard home
        
        Returns:
            Rendered dashboard template
        """
        try:
            stats = self._dashboard_service.get_summary_stats()
            recent_transactions = self._dashboard_service.get_recent_transactions(limit=5)
            # Loan reminders
            reminder_days = int(current_app.config.get('LOAN_REMINDER_DAYS', 7))
            loan_reminders = self._dashboard_service.get_loan_reminders(reminder_days)
            
            # Calculate monthly income and expenses
            now = datetime.now()
            start_of_month = datetime(now.year, now.month, 1)
            
            uid = session.get('user_id')
            income_this_month = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.type == 'Income',
                Transaction.user_id == uid,
                Transaction.date >= start_of_month
            ).scalar() or 0
            
            expenses_this_month = db.session.query(func.sum(Transaction.amount)).filter(
                Transaction.type == 'Expense',
                Transaction.user_id == uid,
                Transaction.date >= start_of_month
            ).scalar() or 0
            
            # Prepare income vs expenses chart data (last 30 days)
            income_vs_expenses_data = self._get_income_vs_expenses_chart_data()
            
            # Prepare expense categories chart data
            expense_categories_data = self._get_expense_categories_chart_data()
            
            return render_template(
                'dashboard.html',
                total_balance=stats.get('total_balance', 0),
                income_this_month=income_this_month,
                expenses_this_month=expenses_this_month,
                account_count=stats.get('account_count', 0),
                recent_transactions=recent_transactions,
                income_vs_expenses_data=income_vs_expenses_data,
                expense_categories_data=expense_categories_data,
                loan_reminders=loan_reminders,
                loan_reminder_days=reminder_days
            )
        except Exception as e:
            flash(f'Error loading dashboard: {str(e)}', 'error')
            import traceback
            traceback.print_exc()
            return render_template(
                'dashboard.html',
                total_balance=0,
                income_this_month=0,
                expenses_this_month=0,
                account_count=0,
                recent_transactions=[],
                income_vs_expenses_data={'labels': [], 'income': [], 'expenses': []},
                expense_categories_data={'labels': [], 'data': []},
                loan_reminders={'overdue': [], 'due_soon': []},
                loan_reminder_days=int(current_app.config.get('LOAN_REMINDER_DAYS', 7))
            )
    
    def _get_income_vs_expenses_chart_data(self, period='30'):
        """
        Lấy dữ liệu biểu đồ thu nhập vs chi tiêu
        
        Args:
            period: '7', '30', '90', 'month', 'year'
        """
        try:
            now = datetime.now()
            labels = []
            income_data = []
            expense_data = []
            
            # Xác định khoảng thời gian
            if period == 'month':
                # Tháng này
                start_date = datetime(now.year, now.month, 1)
                days = (now - start_date).days + 1
            elif period == 'year':
                # Năm này
                start_date = datetime(now.year, 1, 1)
                days = (now - start_date).days + 1
            else:
                # N ngày qua
                days = int(period)
                start_date = now - timedelta(days=days-1)
            
            # Lấy dữ liệu theo ngày
            uid = session.get('user_id')
            for i in range(days-1, -1, -1):
                date = now - timedelta(days=i)
                date_start = datetime(date.year, date.month, date.day)
                date_end = date_start + timedelta(days=1)
                
                # Label
                if days <= 31:
                    labels.append(date.strftime('%d/%m'))
                elif days <= 90:
                    # Hiển thị mỗi 3 ngày
                    if i % 3 == 0:
                        labels.append(date.strftime('%d/%m'))
                    else:
                        labels.append('')
                else:
                    # Hiển thị mỗi 7 ngày
                    if i % 7 == 0:
                        labels.append(date.strftime('%d/%m'))
                    else:
                        labels.append('')
                
                # Income
                income = db.session.query(func.sum(Transaction.amount)).filter(
                    Transaction.type == 'Income',
                    Transaction.user_id == uid,
                    Transaction.date >= date_start,
                    Transaction.date < date_end
                ).scalar() or 0
                income_data.append(float(income))
                
                # Expenses
                expense = db.session.query(func.sum(Transaction.amount)).filter(
                    Transaction.type == 'Expense',
                    Transaction.user_id == uid,
                    Transaction.date >= date_start,
                    Transaction.date < date_end
                ).scalar() or 0
                expense_data.append(float(expense))
            
            return {
                'labels': labels,
                'income': income_data,
                'expenses': expense_data
            }
        except Exception as e:
            print(f"Error getting income vs expenses chart data: {e}")
            import traceback
            traceback.print_exc()
            return {'labels': [], 'income': [], 'expenses': []}
    
    def _get_expense_categories_chart_data(self):
        """Lấy dữ liệu biểu đồ chi tiêu theo danh mục (tháng này)"""
        try:
            now = datetime.now()
            start_of_month = datetime(now.year, now.month, 1)
            
            # Query chi tiêu theo danh mục
            uid = session.get('user_id')
            results = db.session.query(
                Category.name,
                func.sum(Transaction.amount)
            ).join(
                Transaction, Transaction.category_id == Category.id
            ).filter(
                Transaction.type == 'Expense',
                Transaction.user_id == uid,
                Transaction.date >= start_of_month
            ).group_by(Category.id, Category.name).all()
            
            labels = [row[0] for row in results]
            data = [float(row[1]) for row in results]
            
            return {
                'labels': labels,
                'data': data
            }
        except Exception as e:
            print(f"Error getting expense categories chart data: {e}")
            return {'labels': [], 'data': []}



