"""
Loans Controllers - Xử lý HTTP requests cho Loans
"""
from flask import render_template, request
from datetime import datetime
from src.features.base import BaseController
from .services import KhoanNoService, ThanhToanKhoanNoService


class KhoanNoController(BaseController):
    """Controller xử lý các requests liên quan đến Loans (Loan)"""
    
    def index(self):
        """Hiển thị danh sách khoản vay và cho vay"""
        try:
            loans = KhoanNoService.get_by_type('Loan')
            lendings = KhoanNoService.get_by_type('Lending')
            return render_template('loans.html', loans=loans, lendings=lendings)
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('dashboard.index')
    
    def create(self):
        """Tạo khoản vay/cho vay mới"""
        if request.method == 'POST':
            try:
                loan_type = request.form.get('type')
                person_name = request.form.get('person_name')
                principal_amount = float(request.form.get('principal_amount'))
                interest_rate = float(request.form.get('interest_rate', 0))
                loan_date = datetime.strptime(request.form.get('loan_date'), '%Y-%m-%d')
                due_date = datetime.strptime(request.form.get('due_date'), '%Y-%m-%d')
                
                KhoanNoService.create_loan(
                    loan_type, person_name, principal_amount,
                    interest_rate, loan_date, due_date
                )
                self.flash_success(f'Thêm {loan_type} thành công!')
                return self.redirect_to('loans.index')
                
            except ValueError as e:
                self.flash_error(str(e))
                return self.redirect_to('loans.create')
            except Exception as e:
                self.flash_error(f'Lỗi: {str(e)}')
                return self.redirect_to('loans.create')
        
        return render_template('add_loan.html')
    
    def edit(self, loan_id):
        """Sửa khoản vay/cho vay"""
        try:
            loan = KhoanNoService.get_by_id(loan_id)
            
            if request.method == 'POST':
                loan_type = request.form.get('type')
                person_name = request.form.get('person_name')
                principal_amount = float(request.form.get('principal_amount'))
                interest_rate = float(request.form.get('interest_rate', 0))
                loan_date = datetime.strptime(request.form.get('loan_date'), '%Y-%m-%d')
                due_date = datetime.strptime(request.form.get('due_date'), '%Y-%m-%d')
                status = request.form.get('status')
                
                KhoanNoService.update_loan(
                    loan_id, loan_type, person_name, principal_amount,
                    interest_rate, loan_date, due_date, status
                )
                self.flash_success('Cập nhật khoản nợ thành công!')
                return self.redirect_to('loans.index')
            
            return render_template('edit_loan.html', loan=loan)
            
        except ValueError as e:
            self.flash_error(str(e))
            return self.redirect_to('loans.index')
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('loans.index')
    
    def delete(self, loan_id):
        """Xóa khoản vay/cho vay"""
        try:
            KhoanNoService.delete(loan_id)
            self.flash_success('Xóa khoản nợ thành công!')
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
        
        return self.redirect_to('loans.index')
    
    def detail(self, loan_id):
        """Xem chi tiết khoản nợ và lịch sử thanh toán"""
        try:
            from src.models import Account
            
            details = KhoanNoService.get_loan_details(loan_id)
            payments = ThanhToanKhoanNoService.get_payments_by_loan(loan_id)
            accounts = Account.query.all()  # Lấy tất cả tài khoản
            
            return render_template('loan_detail.html', 
                                 details=details,
                                 payments=payments,
                                 accounts=accounts)
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('loans.index')
    
    def add_payment(self, loan_id):
        """Thêm thanh toán cho khoản nợ"""
        if request.method == 'POST':
            try:
                amount = float(request.form.get('amount'))
                payment_date = datetime.strptime(request.form.get('payment_date'), '%Y-%m-%d')
                account_id = request.form.get('account_id')
                # Xử lý account_id: chuyển empty string thành None
                account_id = int(account_id) if account_id and account_id.strip() else None
                
                ThanhToanKhoanNoService.add_payment(
                    loan_id, amount, payment_date, account_id
                )
                self.flash_success('Thêm thanh toán thành công!')
                return self.redirect_to('loans.detail', loan_id=loan_id)
                
            except ValueError as e:
                self.flash_error(str(e))
                return self.redirect_to('loans.detail', loan_id=loan_id)
            except Exception as e:
                self.flash_error(f'Lỗi: {str(e)}')
                return self.redirect_to('loans.detail', loan_id=loan_id)
