"""
Export Controller - Xử lý HTTP requests cho xuất dữ liệu
"""
import io
from flask import send_file, request
from datetime import datetime
from src.features.base import BaseController
from .services import ExportService


class ExportController(BaseController):
    """Controller xử lý xuất dữ liệu"""
    
    def export_transactions_excel(self):
        """Xuất giao dịch ra Excel"""
        try:
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            
            if start_date:
                start_date = datetime.strptime(start_date, '%Y-%m-%d')
            if end_date:
                end_date = datetime.strptime(end_date, '%Y-%m-%d')
            
            excel_file = ExportService.export_transactions_to_excel(start_date, end_date)
            
            filename = f"GiaoDich_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            return send_file(
                excel_file,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=filename
            )
        except Exception as e:
            self.flash_error(f'Lỗi xuất file: {str(e)}')
            return self.redirect_to('transactions.index')
    
    def export_transactions_csv(self):
        """Xuất giao dịch ra CSV"""
        try:
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            
            if start_date:
                start_date = datetime.strptime(start_date, '%Y-%m-%d')
            if end_date:
                end_date = datetime.strptime(end_date, '%Y-%m-%d')
            
            csv_data = ExportService.export_transactions_to_csv(start_date, end_date)
            
            filename = f"GiaoDich_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            return send_file(
                io.BytesIO(csv_data.encode('utf-8-sig')),
                mimetype='text/csv',
                as_attachment=True,
                download_name=filename
            )
        except Exception as e:
            self.flash_error(f'Lỗi xuất file: {str(e)}')
            return self.redirect_to('transactions.index')
    
    def export_accounts_excel(self):
        """Xuất tài khoản ra Excel"""
        try:
            excel_file = ExportService.export_accounts_to_excel()
            filename = f"TaiKhoan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            return send_file(
                excel_file,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=filename
            )
        except Exception as e:
            self.flash_error(f'Lỗi xuất file: {str(e)}')
            return self.redirect_to('accounts.index')
    
    def export_loans_excel(self):
        """Xuất khoản nợ ra Excel"""
        try:
            excel_file = ExportService.export_loans_to_excel()
            filename = f"KhoanNo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            return send_file(
                excel_file,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=filename
            )
        except Exception as e:
            self.flash_error(f'Lỗi xuất file: {str(e)}')
            return self.redirect_to('loans.index')
    
    def index(self):
        """Không sử dụng"""
        return self.redirect_to('dashboard.index')
    
    def create(self):
        """Không sử dụng"""
        return self.redirect_to('dashboard.index')
