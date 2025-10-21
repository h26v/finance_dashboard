"""
Report Controller - Xử lý báo cáo và thống kê
"""
from flask import render_template, flash
from datetime import datetime, timedelta
from src.application.services import DashboardApplicationService
from src.infrastructure.di import get_container


class ReportController:
    """Controller cho Reports & Statistics"""
    
    def __init__(self, dashboard_service: DashboardApplicationService):
        self._dashboard_service = dashboard_service
    
    def index(self):
        """
        GET /reports - Báo cáo tổng quan
        
        Returns:
            Rendered reports template
        """
        try:
            # Get container for accessing repositories
            container = get_container()
            account_repo = container.get('account_repo')
            transaction_repo = container.get('transaction_repo')
            loan_repo = container.get('loan_repo')
            category_repo = container.get('category_repo')
            
            # Get current month date range
            now = datetime.now()
            start_of_month = datetime(now.year, now.month, 1)
            if now.month == 12:
                end_of_month = datetime(now.year + 1, 1, 1) - timedelta(days=1)
            else:
                end_of_month = datetime(now.year, now.month + 1, 1) - timedelta(days=1)
            
            # Calculate monthly income and expenses
            monthly_income = 0
            monthly_expenses = 0
            
            # Get all transactions and filter by this month
            all_transactions = transaction_repo.find_all()
            for tx in all_transactions:
                if start_of_month <= tx.date <= end_of_month:
                    from src.domain.value_objects import TransactionType
                    if tx.transaction_type == TransactionType.INCOME:
                        monthly_income += tx.amount.value
                    elif tx.transaction_type == TransactionType.EXPENSE:
                        monthly_expenses += tx.amount.value
            
            # Get top expense categories (this month)
            category_totals = {}
            for tx in all_transactions:
                if start_of_month <= tx.date <= end_of_month:
                    from src.domain.value_objects import TransactionType
                    if tx.transaction_type == TransactionType.EXPENSE and tx.category_id:
                        if tx.category_id not in category_totals:
                            category_totals[tx.category_id] = 0
                        category_totals[tx.category_id] += tx.amount.value
            
            # Sort and get top 5
            top_categories = []
            sorted_categories = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:5]
            
            for cat_id, total in sorted_categories:
                category = category_repo.find_by_id(cat_id)
                if category:
                    top_categories.append({
                        'name': category.name,
                        'total': total
                    })
            
            # Get all accounts with balances
            accounts = account_repo.find_all()
            account_list = []
            for acc in accounts:
                account_list.append({
                    'name': acc.name,
                    'type': acc.account_type.value,
                    'balance': acc.balance.value
                })
            
            # Get outstanding loans (Active and Overdue)
            from src.domain.value_objects import LoanStatus
            outstanding_loans = []
            all_loans = loan_repo.find_all()
            for loan in all_loans:
                if loan.status in [LoanStatus.ACTIVE, LoanStatus.OVERDUE]:
                    outstanding_loans.append({
                        'person_name': loan.person_name,
                        'type': loan.loan_type.value,
                        'principal_amount': loan.principal_amount.value,
                        'due_date': loan.due_date
                    })
            
            return render_template(
                'reports.html',
                monthly_income=monthly_income,
                monthly_expenses=monthly_expenses,
                top_categories=top_categories,
                accounts=account_list,
                outstanding_loans=outstanding_loans
            )
            
        except Exception as e:
            flash(f'Lỗi khi tải báo cáo: {str(e)}', 'error')
            import traceback
            traceback.print_exc()
            
            # Return empty data on error
            return render_template(
                'reports.html',
                monthly_income=0,
                monthly_expenses=0,
                top_categories=[],
                accounts=[],
                outstanding_loans=[]
            )

