"""
Export Service - Business logic cho xuất dữ liệu
"""
import io
import pandas as pd
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from src.models import db, Transaction, Account, Loan, Category
from src.features.base import BaseService


class ExportService(BaseService):
    """Service xử lý xuất dữ liệu ra Excel/CSV"""
    
    @classmethod
    def export_transactions_to_excel(cls, start_date=None, end_date=None):
        """
        Xuất danh sách giao dịch ra file Excel
        
        Args:
            start_date: Ngày bắt đầu (optional)
            end_date: Ngày kết thúc (optional)
            
        Returns:
            BytesIO object chứa file Excel
        """
        # Query transactions
        query = db.session.query(
            Transaction.id,
            Transaction.date,
            Transaction.type,
            Transaction.amount,
            Transaction.description,
            Account.name.label('account_name'),
            Category.name.label('category_name')
        ).join(Account).outerjoin(Category)
        
        if start_date:
            query = query.filter(Transaction.date >= start_date)
        if end_date:
            query = query.filter(Transaction.date <= end_date)
            
        query = query.order_by(Transaction.date.desc())
        
        # Convert to DataFrame
        results = query.all()
        data = [{
            'ID': r.id,
            'Ngày': r.date.strftime('%d/%m/%Y'),
            'Loại': 'Thu nhập' if r.type == 'Income' else 'Chi tiêu',
            'Số tiền': r.amount,
            'Mô tả': r.description or '',
            'Tài khoản': r.account_name,
            'Danh mục': r.category_name or ''
        } for r in results]
        
        df = pd.DataFrame(data)
        
        # Create Excel file
        output = io.BytesIO()
        wb = Workbook()
        ws = wb.active
        ws.title = "Giao dịch"
        
        # Styling
        header_fill = PatternFill(start_color="1DC962", end_color="1DC962", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Write header
        headers = list(df.columns)
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = border
        
        # Write data
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=False), 2):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                cell.border = border
                
                # Format số tiền
                if c_idx == 4:  # Cột số tiền
                    cell.number_format = '#,##0'
                    cell.alignment = Alignment(horizontal='right')
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Add summary row
        total_income = sum(r.amount for r in results if r.type == 'Income')
        total_expense = sum(r.amount for r in results if r.type == 'Expense')
        
        summary_row = len(data) + 3
        ws.cell(row=summary_row, column=3, value="Tổng thu nhập:").font = Font(bold=True)
        ws.cell(row=summary_row, column=4, value=total_income).number_format = '#,##0'
        
        ws.cell(row=summary_row + 1, column=3, value="Tổng chi tiêu:").font = Font(bold=True)
        ws.cell(row=summary_row + 1, column=4, value=total_expense).number_format = '#,##0'
        
        ws.cell(row=summary_row + 2, column=3, value="Chênh lệch:").font = Font(bold=True)
        net = total_income - total_expense
        cell = ws.cell(row=summary_row + 2, column=4, value=net)
        cell.number_format = '#,##0'
        cell.font = Font(bold=True, color="1DC962" if net >= 0 else "DC1C1C")
        
        wb.save(output)
        output.seek(0)
        return output
    
    @classmethod
    def export_transactions_to_csv(cls, start_date=None, end_date=None):
        """
        Xuất danh sách giao dịch ra file CSV
        
        Args:
            start_date: Ngày bắt đầu (optional)
            end_date: Ngày kết thúc (optional)
            
        Returns:
            String CSV
        """
        query = db.session.query(
            Transaction.id,
            Transaction.date,
            Transaction.type,
            Transaction.amount,
            Transaction.description,
            Account.name.label('account_name'),
            Category.name.label('category_name')
        ).join(Account).outerjoin(Category)
        
        if start_date:
            query = query.filter(Transaction.date >= start_date)
        if end_date:
            query = query.filter(Transaction.date <= end_date)
            
        query = query.order_by(Transaction.date.desc())
        
        results = query.all()
        data = [{
            'ID': r.id,
            'Ngày': r.date.strftime('%d/%m/%Y'),
            'Loại': 'Thu nhập' if r.type == 'Income' else 'Chi tiêu',
            'Số tiền': r.amount,
            'Mô tả': r.description or '',
            'Tài khoản': r.account_name,
            'Danh mục': r.category_name or ''
        } for r in results]
        
        df = pd.DataFrame(data)
        
        output = io.StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')  # utf-8-sig for Excel compatibility
        return output.getvalue()
    
    @classmethod
    def export_accounts_to_excel(cls):
        """Xuất danh sách tài khoản ra Excel"""
        accounts = Account.query.all()
        
        data = [{
            'ID': acc.id,
            'Tên tài khoản': acc.name,
            'Loại': acc.type,
            'Số dư': acc.balance
        } for acc in accounts]
        
        df = pd.DataFrame(data)
        
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Tài khoản')
            
            # Format
            workbook = writer.book
            worksheet = writer.sheets['Tài khoản']
            
            # Header styling
            for cell in worksheet[1]:
                cell.fill = PatternFill(start_color="1DC962", end_color="1DC962", fill_type="solid")
                cell.font = Font(bold=True, color="FFFFFF")
                
            # Format số tiền
            for row in worksheet.iter_rows(min_row=2, max_row=len(data)+1, min_col=4, max_col=4):
                for cell in row:
                    cell.number_format = '#,##0'
        
        output.seek(0)
        return output
    
    @classmethod
    def export_loans_to_excel(cls):
        """Xuất danh sách khoản vay/cho vay ra Excel"""
        loans = Loan.query.all()
        
        data = [{
            'ID': loan.id,
            'Loại': 'Vay' if loan.type == 'Loan' else 'Cho vay',
            'Người': loan.person_name,
            'Số tiền gốc': loan.principal_amount,
            'Lãi suất (%)': loan.interest_rate,
            'Ngày vay': loan.loan_date.strftime('%d/%m/%Y'),
            'Ngày đến hạn': loan.due_date.strftime('%d/%m/%Y'),
            'Trạng thái': loan.status
        } for loan in loans]
        
        df = pd.DataFrame(data)
        
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Khoản nợ')
            
            workbook = writer.book
            worksheet = writer.sheets['Khoản nợ']
            
            for cell in worksheet[1]:
                cell.fill = PatternFill(start_color="1DC962", end_color="1DC962", fill_type="solid")
                cell.font = Font(bold=True, color="FFFFFF")
        
        output.seek(0)
        return output
