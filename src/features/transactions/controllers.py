"""
GiaoDich Controllers - Xử lý HTTP requests cho GiaoDich
"""
from flask import render_template, request
from datetime import datetime
from src.features.base import BaseController
from .services import GiaoDichService, DanhMucService
from src.features.accounts.services import TaiKhoanService


class GiaoDichController(BaseController):
    """Controller xử lý các requests liên quan đến GiaoDich (Transaction)"""
    
    def index(self):
        """Hiển thị danh sách giao dịch với filtering"""
        try:
            page = request.args.get('page', 1, type=int)
            account_filter = request.args.get('account', type=int)
            category_filter = request.args.get('category', type=int)
            type_filter = request.args.get('type')
            
            transactions = GiaoDichService.get_with_filters(
                page=page,
                account_filter=account_filter,
                category_filter=category_filter,
                type_filter=type_filter
            )
            
            accounts = TaiKhoanService.get_all()
            categories = DanhMucService.get_all()
            
            return render_template('transactions.html',
                                 transactions=transactions,
                                 accounts=accounts,
                                 categories=categories)
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('dashboard.index')
    
    def create(self):
        """Tạo giao dịch mới"""
        if request.method == 'POST':
            try:
                transaction_type = request.form.get('type')
                amount = float(request.form.get('amount'))
                description = request.form.get('description')
                account_id = int(request.form.get('account_id'))
                category_id = int(request.form.get('category_id'))
                date_str = request.form.get('date')
                date = datetime.strptime(date_str, '%Y-%m-%d')
                
                GiaoDichService.create_transaction(
                    transaction_type, amount, description,
                    account_id, category_id, date
                )
                self.flash_success('Thêm giao dịch thành công!')
                return self.redirect_to('giao_dich.index')
                
            except ValueError as e:
                self.flash_error(str(e))
                return self.redirect_to('giao_dich.create')
            except Exception as e:
                self.flash_error(f'Lỗi: {str(e)}')
                return self.redirect_to('giao_dich.create')
        
        accounts = TaiKhoanService.get_all()
        categories = DanhMucService.get_all()
        return render_template('add_transaction.html', 
                             accounts=accounts, 
                             categories=categories)
    
    def edit(self, transaction_id):
        """Sửa giao dịch"""
        try:
            transaction = GiaoDichService.get_by_id(transaction_id)
            
            if request.method == 'POST':
                transaction_type = request.form.get('type')
                amount = float(request.form.get('amount'))
                description = request.form.get('description')
                account_id = int(request.form.get('account_id'))
                category_id = int(request.form.get('category_id'))
                date_str = request.form.get('date')
                date = datetime.strptime(date_str, '%Y-%m-%d')
                
                GiaoDichService.update_transaction(
                    transaction_id, transaction_type, amount, 
                    description, account_id, category_id, date
                )
                self.flash_success('Cập nhật giao dịch thành công!')
                return self.redirect_to('giao_dich.index')
            
            accounts = TaiKhoanService.get_all()
            categories = DanhMucService.get_all()
            return render_template('edit_transaction.html',
                                 transaction=transaction,
                                 accounts=accounts,
                                 categories=categories)
        except ValueError as e:
            self.flash_error(str(e))
            return self.redirect_to('giao_dich.index')
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
            return self.redirect_to('giao_dich.index')
    
    def delete(self, transaction_id):
        """Xóa giao dịch"""
        try:
            GiaoDichService.delete_transaction(transaction_id)
            self.flash_success('Xóa giao dịch thành công!')
        except Exception as e:
            self.flash_error(f'Lỗi: {str(e)}')
        
        return self.redirect_to('giao_dich.index')
