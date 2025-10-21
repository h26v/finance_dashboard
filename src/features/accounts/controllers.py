"""
TaiKhoan Controllers - Xử lý HTTP requests cho TaiKhoan
"""
from flask import render_template, request, redirect, url_for
from src.features.base import BaseController
from .services import TaiKhoanService


class TaiKhoanController(BaseController):
    """Controller xử lý các requests liên quan đến TaiKhoan (Account)"""
    
    def index(self):
        """Hiển thị danh sách tất cả tài khoản"""
        try:
            accounts = TaiKhoanService.get_all()
            total_balance = TaiKhoanService.get_total_balance()
            return render_template('accounts.html', 
                                 accounts=accounts, 
                                 total_balance=total_balance)
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('dashboard.index')
    
    def create(self):
        """Tạo tài khoản mới (GET: form, POST: xử lý)"""
        if request.method == 'POST':
            try:
                name = request.form.get('name')
                account_type = request.form.get('type')
                balance = float(request.form.get('balance', 0))
                
                TaiKhoanService.create_account(name, account_type, balance)
                self.flash_success('Thêm tài khoản thành công!')
                return self.redirect_to('tai_khoan.index')
                
            except ValueError as e:
                self.flash_error(str(e))
                return self.redirect_to('tai_khoan.create')
            except Exception as e:
                self.flash_error(f'Lỗi: {str(e)}')
                return self.redirect_to('tai_khoan.create')
        
        return render_template('add_account.html')
    
    def edit(self, account_id):
        """Sửa tài khoản (GET: form, POST: xử lý)"""
        try:
            account = TaiKhoanService.get_by_id(account_id)
            
            if request.method == 'POST':
                name = request.form.get('name')
                account_type = request.form.get('type')
                balance = float(request.form.get('balance', 0))
                
                TaiKhoanService.update_account(account_id, name, account_type, balance)
                self.flash_success('Cập nhật tài khoản thành công!')
                return self.redirect_to('tai_khoan.index')
            
            return render_template('edit_account.html', account=account)
            
        except ValueError as e:
            self.flash_error(str(e))
            return self.redirect_to('tai_khoan.index')
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('tai_khoan.index')
    
    def delete(self, account_id):
        """Xóa tài khoản"""
        try:
            TaiKhoanService.delete_account(account_id)
            self.flash_success('Xóa tài khoản thành công!')
        except ValueError as e:
            self.flash_error(str(e))
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
        
        return self.redirect_to('tai_khoan.index')
    
    def transfer(self):
        """Chuyển tiền giữa các tài khoản"""
        if request.method == 'POST':
            try:
                from_account_id = int(request.form.get('from_account'))
                to_account_id = int(request.form.get('to_account'))
                amount = float(request.form.get('amount'))
                description = request.form.get('description', 'Chuyển tiền nội bộ')
                
                TaiKhoanService.transfer_money(from_account_id, to_account_id, amount, description)
                self.flash_success('Chuyển tiền thành công!')
                return self.redirect_to('tai_khoan.index')
                
            except ValueError as e:
                self.flash_error(str(e))
                return self.redirect_to('tai_khoan.transfer')
            except Exception as e:
                self.flash_error(f'Lỗi: {str(e)}')
                return self.redirect_to('tai_khoan.transfer')
        
        accounts = TaiKhoanService.get_all()
        return render_template('transfer_money.html', accounts=accounts)
