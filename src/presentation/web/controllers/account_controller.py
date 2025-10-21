"""
Account Controller - HTTP Request Handler với Dependency Injection

Controller CHỈ handle HTTP concerns:
- Parse request
- Call Application Service
- Return response

KHÔNG có business logic!
"""
from flask import render_template, request, redirect, url_for, flash
from src.application.services import AccountApplicationService
from src.domain.exceptions import DomainException


class AccountController:
    """
    Controller cho Account endpoints.
    
    Dependencies được inject qua constructor (DI).
    """
    
    def __init__(self, account_service: AccountApplicationService):
        """
        Khởi tạo controller với dependencies.
        
        Args:
            account_service: Application service (injected)
        """
        self._account_service = account_service
    
    def index(self):
        """
        GET /accounts - List all accounts
        
        Returns:
            Rendered template
        """
        try:
            accounts = self._account_service.get_all_accounts()
            total_balance = self._account_service.get_total_balance()
            
            return render_template(
                'accounts.html',
                accounts=accounts,
                total_balance=total_balance
            )
        except Exception as e:
            flash(f'Error loading accounts: {str(e)}', 'error')
            return redirect(url_for('dashboard.index'))
    
    def create(self):
        """
        GET/POST /accounts/add - Create new account
        
        Returns:
            Rendered template or redirect
        """
        if request.method == 'POST':
            try:
                # Parse request
                name = request.form.get('name')
                account_type = request.form.get('type')
                balance = float(request.form.get('balance', 0))
                
                # Call application service
                account_id = self._account_service.create_account(
                    name=name,
                    account_type_str=account_type,
                    initial_balance=balance
                )
                
                flash(f'Account created successfully! (ID: {account_id})', 'success')
                return redirect(url_for('accounts.index'))
                
            except DomainException as e:
                # Domain/Business logic error
                flash(f'Business rule violation: {str(e)}', 'error')
                return redirect(url_for('accounts.create'))
            except Exception as e:
                # Other errors
                flash(f'Error: {str(e)}', 'error')
                return redirect(url_for('accounts.create'))
        
        # GET request - show form
        return render_template('add_account.html')
    
    def edit(self, account_id: int):
        """
        GET/POST /accounts/<id>/edit - Edit account
        
        Args:
            account_id: ID of account to edit
            
        Returns:
            Rendered template or redirect
        """
        try:
            account = self._account_service.get_account_by_id(account_id)
            
            if account is None:
                flash(f'Account {account_id} not found', 'error')
                return redirect(url_for('accounts.index'))
            
            if request.method == 'POST':
                # Parse request
                name = request.form.get('name')
                account_type = request.form.get('type')
                balance = float(request.form.get('balance'))
                
                # Call application service
                self._account_service.update_account(
                    account_id=account_id,
                    name=name,
                    account_type_str=account_type,
                    balance=balance
                )
                
                flash('Account updated successfully!', 'success')
                return redirect(url_for('accounts.index'))
            
            # GET request - show form
            return render_template('edit_account.html', account=account)
            
        except DomainException as e:
            flash(f'Business rule violation: {str(e)}', 'error')
            return redirect(url_for('accounts.index'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('accounts.index'))
    
    def delete(self, account_id: int):
        """
        POST /accounts/<id>/delete - Delete account
        
        Args:
            account_id: ID of account to delete
            
        Returns:
            Redirect
        """
        try:
            self._account_service.delete_account(account_id)
            flash('Account deleted successfully!', 'success')
        except DomainException as e:
            flash(f'Cannot delete: {str(e)}', 'error')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
        
        return redirect(url_for('accounts.index'))
    
    def transfer(self):
        """
        GET/POST /accounts/transfer - Transfer money
        
        Returns:
            Rendered template or redirect
        """
        if request.method == 'POST':
            try:
                # Parse request
                from_account_id = int(request.form.get('from_account'))
                to_account_id = int(request.form.get('to_account'))
                amount = float(request.form.get('amount'))
                description = request.form.get('description', 'Transfer')
                
                # Call application service
                result = self._account_service.transfer_money(
                    from_account_id=from_account_id,
                    to_account_id=to_account_id,
                    amount=amount,
                    description=description
                )
                
                flash(
                    f'Transferred {amount} from {result["from_account"]} '
                    f'to {result["to_account"]}',
                    'success'
                )
                return redirect(url_for('accounts.index'))
                
            except DomainException as e:
                flash(f'Transfer failed: {str(e)}', 'error')
                return redirect(url_for('accounts.transfer'))
            except Exception as e:
                flash(f'Error: {str(e)}', 'error')
                return redirect(url_for('accounts.transfer'))
        
        # GET request - show form
        accounts = self._account_service.get_all_accounts()
        return render_template('transfer_money.html', accounts=accounts)



