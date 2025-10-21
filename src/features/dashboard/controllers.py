"""
Dashboard Controllers - Xử lý HTTP requests cho Dashboard
"""
from flask import render_template
from src.features.base import BaseController
from .services import DashboardService, ReportService


class DashboardController(BaseController):
    """Controller xử lý dashboard"""
    
    def index(self):
        """Trang tổng quan chính"""
        try:
            # Số liệu tổng quan
            summary = DashboardService.get_summary_stats()
            
            # Dữ liệu biểu đồ
            income_vs_expenses_data = DashboardService.get_income_vs_expenses_chart_data()
            expense_categories_data = DashboardService.get_expense_categories_chart_data()
            
            # Giao dịch gần đây
            recent_transactions = DashboardService.get_recent_transactions()
            
            return render_template(
                'dashboard.html',
                total_balance=summary['total_balance'],
                income_this_month=summary['income_this_month'],
                expenses_this_month=summary['expenses_this_month'],
                recent_transactions=recent_transactions,
                income_vs_expenses_data=income_vs_expenses_data,
                expense_categories_data=expense_categories_data
            )
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return render_template('dashboard.html')
    
    def create(self):
        """Không sử dụng cho dashboard"""
        return self.redirect_to('dashboard.index')


class ReportController(BaseController):
    """Controller xử lý báo cáo"""
    
    def index(self):
        """Trang báo cáo tài chính"""
        try:
            # Báo cáo tháng
            monthly_report = ReportService.get_monthly_report()
            
            # Tổng quan tài khoản
            accounts_overview = ReportService.get_accounts_overview()
            
            # Tổng quan khoản nợ
            loans_overview = ReportService.get_loans_overview()
            
            return render_template(
                'reports.html',
                monthly_income=monthly_report['monthly_income'],
                monthly_expenses=monthly_report['monthly_expenses'],
                top_categories=monthly_report['top_categories'],
                accounts=accounts_overview['accounts'],
                outstanding_loans=loans_overview['active_loans']
            )
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            # Trả về dữ liệu rỗng thay vì không có data
            return render_template(
                'reports.html',
                monthly_income=0,
                monthly_expenses=0,
                top_categories=[],
                accounts=[],
                outstanding_loans=[]
            )
    
    def create(self):
        """Không sử dụng cho reports"""
        return self.redirect_to('reports.index')
