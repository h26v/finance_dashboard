"""
Transaction Controller - HTTP Request Handler với Dependency Injection

Controller CHỈ handle HTTP concerns:
- Parse request
- Call Application Service
- Return response

KHÔNG có business logic!
"""
from flask import render_template, request, redirect, url_for, flash
from src.application.services import TransactionApplicationService, AccountApplicationService
from src.domain.exceptions import DomainException
from src.domain.repositories import ICategoryRepository


class TransactionController:
    """
    Controller cho Transaction endpoints.
    
    Dependencies được inject qua constructor (DI).
    """
    
    def __init__(
        self, 
        transaction_service: TransactionApplicationService,
        account_service: AccountApplicationService,
        category_repo: ICategoryRepository
    ):
        """
        Khởi tạo controller với dependencies.
        
        Args:
            transaction_service: Application service cho Transaction (injected)
            account_service: Application service cho Account (injected)
            category_repo: Repository cho Category (injected)
        """
        self._transaction_service = transaction_service
        self._account_service = account_service
        self._category_repo = category_repo
    
    def index(self):
        """
        GET /transactions - List all transactions với filtering
        
        Returns:
            Rendered template
        """
        try:
            # Get filter parameters
            page = request.args.get('page', 1, type=int)
            search = request.args.get('search', '')
            account_id = request.args.get('account', type=int)
            category_id = request.args.get('category', type=int)
            trans_type = request.args.get('type', '')
            
            # Get all transactions
            all_transactions = self._transaction_service.get_all_transactions()
            
            # Load accounts and categories
            accounts = self._account_service.get_all_accounts()
            categories = self._category_repo.find_all()
            
            # Create lookup dictionaries
            accounts_dict = {a.id: a for a in accounts}
            categories_dict = {c.id: c for c in categories}
            
            # Attach account and category to each transaction (for template)
            for transaction in all_transactions:
                transaction.account = accounts_dict.get(transaction.account_id)
                transaction.category = categories_dict.get(transaction.category_id)
            
            # Apply filters
            filtered_transactions = all_transactions
            
            if search:
                filtered_transactions = [
                    t for t in filtered_transactions 
                    if search.lower() in t.description.lower()
                ]
            
            if account_id:
                filtered_transactions = [
                    t for t in filtered_transactions 
                    if t.account_id == account_id
                ]
            
            if category_id:
                filtered_transactions = [
                    t for t in filtered_transactions 
                    if t.category_id == category_id
                ]
            
            if trans_type:
                filtered_transactions = [
                    t for t in filtered_transactions 
                    if t.type.lower() == trans_type.lower()
                ]
            
            # Sort by date descending
            filtered_transactions.sort(key=lambda x: x.date, reverse=True)
            
            # Simple pagination
            per_page = 10
            total = len(filtered_transactions)
            pages = (total + per_page - 1) // per_page
            start = (page - 1) * per_page
            end = start + per_page
            
            transactions = filtered_transactions[start:end]
            
            # Create pagination object
            class Pagination:
                def __init__(self, items, page, pages, total):
                    self.items = items
                    self.page = page
                    self.pages = pages
                    self.total = total
                    self.has_prev = page > 1
                    self.has_next = page < pages
                    self.prev_num = page - 1 if page > 1 else None
                    self.next_num = page + 1 if page < pages else None
            
            pagination = Pagination(transactions, page, pages, total)
            
            return render_template(
                'transactions.html',
                transactions=pagination,
                accounts=accounts,
                categories=categories
            )
        except Exception as e:
            flash(f'Lỗi khi tải danh sách giao dịch: {str(e)}', 'error')
            return redirect(url_for('dashboard.index'))
    
    def create(self):
        """
        GET/POST /transactions/add - Create new transaction
        
        Returns:
            Rendered template or redirect
        """
        if request.method == 'POST':
            try:
                # Parse request
                transaction_type = request.form.get('type')
                # Remove commas from amount before converting to float
                amount_str = request.form.get('amount').replace(',', '')
                amount = float(amount_str)
                description = request.form.get('description')
                account_id = int(request.form.get('account_id'))
                category_id = int(request.form.get('category_id'))
                date = request.form.get('date')
                
                # Call application service
                transaction_id = self._transaction_service.create_transaction(
                    transaction_type=transaction_type,
                    amount=amount,
                    date_str=date,
                    description=description,
                    account_id=account_id,
                    category_id=category_id
                )
                
                flash(f'Thêm giao dịch thành công! (ID: {transaction_id})', 'success')
                return redirect(url_for('transactions.index'))
                
            except DomainException as e:
                # Domain/Business logic error
                flash(f'Lỗi nghiệp vụ: {str(e)}', 'error')
                return redirect(url_for('transactions.create'))
            except Exception as e:
                # Other errors
                flash(f'Lỗi: {str(e)}', 'error')
                return redirect(url_for('transactions.create'))
        
        # GET request - show form
        accounts = self._account_service.get_all_accounts()
        categories = self._category_repo.find_all()
        return render_template(
            'add_transaction.html',
            accounts=accounts,
            categories=categories
        )
    
    def edit(self, transaction_id: int):
        """
        GET/POST /transactions/<id>/edit - Edit transaction
        
        Args:
            transaction_id: ID of transaction to edit
            
        Returns:
            Rendered template or redirect
        """
        try:
            transaction = self._transaction_service.get_transaction_by_id(transaction_id)
            
            if transaction is None:
                flash(f'Không tìm thấy giao dịch {transaction_id}', 'error')
                return redirect(url_for('transactions.index'))
            
            if request.method == 'POST':
                # Parse request
                transaction_type = request.form.get('type')
                # Remove commas from amount before converting to float
                amount_str = request.form.get('amount').replace(',', '')
                amount = float(amount_str)
                description = request.form.get('description')
                account_id = int(request.form.get('account_id'))
                category_id = int(request.form.get('category_id'))
                date = request.form.get('date')
                
                # For edit, we need to delete old and create new
                # to maintain balance consistency
                self._transaction_service.delete_transaction(transaction_id)
                new_id = self._transaction_service.create_transaction(
                    transaction_type=transaction_type,
                    amount=amount,
                    date_str=date,
                    description=description,
                    account_id=account_id,
                    category_id=category_id
                )
                
                flash('Cập nhật giao dịch thành công!', 'success')
                return redirect(url_for('transactions.index'))
            
            # GET request - show form
            accounts = self._account_service.get_all_accounts()
            categories = self._category_repo.find_all()
            return render_template(
                'edit_transaction.html',
                transaction=transaction,
                accounts=accounts,
                categories=categories
            )
            
        except DomainException as e:
            flash(f'Lỗi nghiệp vụ: {str(e)}', 'error')
            return redirect(url_for('transactions.index'))
        except Exception as e:
            flash(f'Lỗi: {str(e)}', 'error')
            return redirect(url_for('transactions.index'))
    
    def delete(self, transaction_id: int):
        """
        POST /transactions/<id>/delete - Delete transaction
        
        Args:
            transaction_id: ID of transaction to delete
            
        Returns:
            Redirect
        """
        try:
            self._transaction_service.delete_transaction(transaction_id)
            flash('Xóa giao dịch thành công!', 'success')
        except DomainException as e:
            flash(f'Không thể xóa: {str(e)}', 'error')
        except Exception as e:
            flash(f'Lỗi: {str(e)}', 'error')
        
        return redirect(url_for('transactions.index'))



