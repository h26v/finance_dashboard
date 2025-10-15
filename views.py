from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Account, Transaction, Category, Loan
from sqlalchemy import func, desc, extract
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def dashboard():
    # --- Dữ liệu cho các thẻ tóm tắt ---
    total_balance = db.session.query(func.sum(Account.balance)).scalar() or 0
    
    # Tính thu nhập và chi tiêu tháng này
    first_day_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    income_this_month = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.type == 'Income',
        Transaction.date >= first_day_of_month
    ).scalar() or 0

    expenses_this_month = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.type == 'Expense',
        Transaction.date >= first_day_of_month
    ).scalar() or 0

    # --- Dữ liệu cho biểu đồ Line: Thu nhập vs Chi tiêu ---
    income_vs_expenses_data = {
        'labels': [],
        'income': [],
        'expenses': []
    }
    
    # Lấy dữ liệu 6 tháng gần nhất từ database
    current_date = datetime.now()
    for i in range(5, -1, -1):
        # Tính tháng hiện tại - i tháng
        target_month = current_date.month - i
        target_year = current_date.year
        
        # Xử lý trường hợp tháng âm (quay về năm trước)
        while target_month <= 0:
            target_month += 12
            target_year -= 1
        
        # Lấy thu nhập tháng này
        monthly_income = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Income',
            extract('year', Transaction.date) == target_year,
            extract('month', Transaction.date) == target_month
        ).scalar() or 0
        
        # Lấy chi tiêu tháng này
        monthly_expenses = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.type == 'Expense',
            extract('year', Transaction.date) == target_year,
            extract('month', Transaction.date) == target_month
        ).scalar() or 0
        
        # Tạo label cho tháng
        month_date = datetime(target_year, target_month, 1)
        income_vs_expenses_data['labels'].append(month_date.strftime('%b %Y'))
        income_vs_expenses_data['income'].append(float(monthly_income))
        income_vs_expenses_data['expenses'].append(float(monthly_expenses))

    # --- Dữ liệu cho biểu đồ Donut: Phân loại chi tiêu ---
    expense_categories = db.session.query(
        Category.name, 
        func.sum(Transaction.amount).label('total')
    ).join(Transaction).filter(
        Transaction.type == 'Expense',
        Transaction.date >= first_day_of_month
    ).group_by(Category.name).order_by(desc('total')).all()
    
    expense_categories_data = {
        'labels': [c.name for c in expense_categories],
        'data': [float(c.total) for c in expense_categories]
    }

    # --- Dữ liệu cho Giao dịch gần đây ---
    recent_transactions = Transaction.query.order_by(Transaction.date.desc()).limit(5).all()

    return render_template(
        'dashboard.html',
        total_balance=total_balance,
        income_this_month=income_this_month,
        expenses_this_month=expenses_this_month,
        recent_transactions=recent_transactions,
        income_vs_expenses_data=income_vs_expenses_data,
        expense_categories_data=expense_categories_data
    )

# ==================== ACCOUNT MANAGEMENT ====================

@main_bp.route('/accounts')
def accounts():
    """Display all accounts with their balances"""
    accounts = Account.query.all()
    total_balance = db.session.query(func.sum(Account.balance)).scalar() or 0
    return render_template('accounts.html', accounts=accounts, total_balance=total_balance)

@main_bp.route('/accounts/add', methods=['GET', 'POST'])
def add_account():
    """Add a new account"""
    if request.method == 'POST':
        name = request.form.get('name')
        account_type = request.form.get('type')
        balance = float(request.form.get('balance', 0))
        
        if not name or not account_type:
            flash('Name and type are required', 'error')
            return redirect(url_for('main.add_account'))
        
        account = Account(name=name, type=account_type, balance=balance)
        db.session.add(account)
        db.session.commit()
        flash('Account added successfully!', 'success')
        return redirect(url_for('main.accounts'))
    
    return render_template('add_account.html')

@main_bp.route('/accounts/<int:account_id>/edit', methods=['GET', 'POST'])
def edit_account(account_id):
    """Edit an existing account"""
    account = Account.query.get_or_404(account_id)
    
    if request.method == 'POST':
        account.name = request.form.get('name')
        account.type = request.form.get('type')
        account.balance = float(request.form.get('balance', 0))
        
        db.session.commit()
        flash('Account updated successfully!', 'success')
        return redirect(url_for('main.accounts'))
    
    return render_template('edit_account.html', account=account)

@main_bp.route('/accounts/<int:account_id>/delete', methods=['POST'])
def delete_account(account_id):
    """Delete an account"""
    account = Account.query.get_or_404(account_id)
    
    # Check if account has transactions
    if account.transactions:
        flash('Cannot delete account with existing transactions', 'error')
        return redirect(url_for('main.accounts'))
    
    db.session.delete(account)
    db.session.commit()
    flash('Account deleted successfully!', 'success')
    return redirect(url_for('main.accounts'))

@main_bp.route('/accounts/transfer', methods=['GET', 'POST'])
def transfer_money():
    """Transfer money between accounts"""
    if request.method == 'POST':
        from_account_id = int(request.form.get('from_account'))
        to_account_id = int(request.form.get('to_account'))
        amount = float(request.form.get('amount'))
        description = request.form.get('description', 'Internal Transfer')
        
        if from_account_id == to_account_id:
            flash('Cannot transfer to the same account', 'error')
            return redirect(url_for('main.transfer_money'))
        
        from_account = Account.query.get(from_account_id)
        to_account = Account.query.get(to_account_id)
        
        if from_account.balance < amount:
            flash('Insufficient balance in source account', 'error')
            return redirect(url_for('main.transfer_money'))
        
        # Update balances
        from_account.balance -= amount
        to_account.balance += amount
        
        # Get transfer category
        transfer_category = Category.query.filter_by(name='Transfer').first()
        if not transfer_category:
            # Create transfer category if it doesn't exist
            transfer_category = Category(name='Transfer', type='Expense')
            db.session.add(transfer_category)
            db.session.flush()  # Get the ID
        
        # Create transfer transactions
        transfer_out = Transaction(
            type='Expense',
            amount=amount,
            description=f"Transfer to {to_account.name}: {description}",
            account_id=from_account_id,
            category_id=transfer_category.id
        )
        
        transfer_in = Transaction(
            type='Income',
            amount=amount,
            description=f"Transfer from {from_account.name}: {description}",
            account_id=to_account_id,
            category_id=transfer_category.id
        )
        
        db.session.add_all([transfer_out, transfer_in])
        db.session.commit()
        flash('Transfer completed successfully!', 'success')
        return redirect(url_for('main.accounts'))
    
    accounts = Account.query.all()
    return render_template('transfer_money.html', accounts=accounts)

# ==================== TRANSACTION MANAGEMENT ====================

@main_bp.route('/transactions')
def transactions():
    """Display all transactions with filtering and pagination"""
    page = request.args.get('page', 1, type=int)
    account_filter = request.args.get('account', type=int)
    category_filter = request.args.get('category', type=int)
    type_filter = request.args.get('type')
    
    query = Transaction.query
    
    if account_filter:
        query = query.filter(Transaction.account_id == account_filter)
    if category_filter:
        query = query.filter(Transaction.category_id == category_filter)
    if type_filter:
        query = query.filter(Transaction.type == type_filter)
    
    transactions = query.order_by(Transaction.date.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    accounts = Account.query.all()
    categories = Category.query.all()
    
    return render_template('transactions.html', 
                         transactions=transactions,
                         accounts=accounts,
                         categories=categories)

@main_bp.route('/transactions/add', methods=['GET', 'POST'])
def add_transaction():
    """Add a new transaction"""
    if request.method == 'POST':
        transaction_type = request.form.get('type')
        amount = float(request.form.get('amount'))
        description = request.form.get('description')
        account_id = int(request.form.get('account_id'))
        category_id = int(request.form.get('category_id'))
        date = datetime.strptime(request.form.get('date'), '%Y-%m-%d')
        
        # Update account balance
        account = Account.query.get(account_id)
        if transaction_type == 'Income':
            account.balance += amount
        else:
            if account.balance < amount:
                flash('Insufficient balance', 'error')
                return redirect(url_for('main.add_transaction'))
            account.balance -= amount
        
        transaction = Transaction(
            type=transaction_type,
            amount=amount,
            description=description,
            account_id=account_id,
            category_id=category_id,
            date=date
        )
        
        db.session.add(transaction)
        db.session.commit()
        flash('Transaction added successfully!', 'success')
        return redirect(url_for('main.transactions'))
    
    accounts = Account.query.all()
    categories = Category.query.all()
    return render_template('add_transaction.html', accounts=accounts, categories=categories)

@main_bp.route('/transactions/<int:transaction_id>/edit', methods=['GET', 'POST'])
def edit_transaction(transaction_id):
    """Edit an existing transaction"""
    transaction = Transaction.query.get_or_404(transaction_id)
    
    if request.method == 'POST':
        old_amount = transaction.amount
        old_type = transaction.type
        old_account_id = transaction.account_id
        
        # Revert old transaction effect
        old_account = Account.query.get(old_account_id)
        if old_type == 'Income':
            old_account.balance -= old_amount
        else:
            old_account.balance += old_amount
        
        # Update transaction
        transaction.type = request.form.get('type')
        transaction.amount = float(request.form.get('amount'))
        transaction.description = request.form.get('description')
        transaction.account_id = int(request.form.get('account_id'))
        transaction.category_id = int(request.form.get('category_id'))
        transaction.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d')
        
        # Apply new transaction effect
        new_account = Account.query.get(transaction.account_id)
        if transaction.type == 'Income':
            new_account.balance += transaction.amount
        else:
            if new_account.balance < transaction.amount:
                flash('Insufficient balance', 'error')
                return redirect(url_for('main.edit_transaction', transaction_id=transaction_id))
            new_account.balance -= transaction.amount
        
        db.session.commit()
        flash('Transaction updated successfully!', 'success')
        return redirect(url_for('main.transactions'))
    
    accounts = Account.query.all()
    categories = Category.query.all()
    return render_template('edit_transaction.html', 
                         transaction=transaction,
                         accounts=accounts,
                         categories=categories)

@main_bp.route('/transactions/<int:transaction_id>/delete', methods=['POST'])
def delete_transaction(transaction_id):
    """Delete a transaction"""
    transaction = Transaction.query.get_or_404(transaction_id)
    
    # Revert transaction effect on account balance
    account = Account.query.get(transaction.account_id)
    if transaction.type == 'Income':
        account.balance -= transaction.amount
    else:
        account.balance += transaction.amount
    
    db.session.delete(transaction)
    db.session.commit()
    flash('Transaction deleted successfully!', 'success')
    return redirect(url_for('main.transactions'))

# ==================== LOAN MANAGEMENT ====================

@main_bp.route('/loans')
def loans():
    """Display all loans and lendings"""
    loans = Loan.query.filter(Loan.type == 'Loan').all()
    lendings = Loan.query.filter(Loan.type == 'Lending').all()
    return render_template('loans.html', loans=loans, lendings=lendings)

@main_bp.route('/loans/add', methods=['GET', 'POST'])
def add_loan():
    """Add a new loan or lending"""
    if request.method == 'POST':
        loan_type = request.form.get('type')
        person_name = request.form.get('person_name')
        principal_amount = float(request.form.get('principal_amount'))
        interest_rate = float(request.form.get('interest_rate', 0))
        loan_date = datetime.strptime(request.form.get('loan_date'), '%Y-%m-%d')
        due_date = datetime.strptime(request.form.get('due_date'), '%Y-%m-%d')
        
        loan = Loan(
            type=loan_type,
            person_name=person_name,
            principal_amount=principal_amount,
            interest_rate=interest_rate,
            loan_date=loan_date,
            due_date=due_date,
            status='Active'
        )
        
        db.session.add(loan)
        db.session.commit()
        flash(f'{loan_type} added successfully!', 'success')
        return redirect(url_for('main.loans'))
    
    return render_template('add_loan.html')

@main_bp.route('/loans/<int:loan_id>/edit', methods=['GET', 'POST'])
def edit_loan(loan_id):
    """Edit a loan or lending"""
    loan = Loan.query.get_or_404(loan_id)
    
    if request.method == 'POST':
        loan.type = request.form.get('type')
        loan.person_name = request.form.get('person_name')
        loan.principal_amount = float(request.form.get('principal_amount'))
        loan.interest_rate = float(request.form.get('interest_rate', 0))
        loan.loan_date = datetime.strptime(request.form.get('loan_date'), '%Y-%m-%d')
        loan.due_date = datetime.strptime(request.form.get('due_date'), '%Y-%m-%d')
        loan.status = request.form.get('status')
        
        db.session.commit()
        flash('Loan updated successfully!', 'success')
        return redirect(url_for('main.loans'))
    
    return render_template('edit_loan.html', loan=loan)

@main_bp.route('/loans/<int:loan_id>/delete', methods=['POST'])
def delete_loan(loan_id):
    """Delete a loan or lending"""
    loan = Loan.query.get_or_404(loan_id)
    db.session.delete(loan)
    db.session.commit()
    flash('Loan deleted successfully!', 'success')
    return redirect(url_for('main.loans'))

# ==================== REPORTS AND ANALYTICS ====================

@main_bp.route('/reports')
def reports():
    """Display financial reports and analytics"""
    # Income vs Expenses for current month
    first_day_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    monthly_income = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.type == 'Income',
        Transaction.date >= first_day_of_month
    ).scalar() or 0
    
    monthly_expenses = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.type == 'Expense',
        Transaction.date >= first_day_of_month
    ).scalar() or 0
    
    # Top expense categories
    top_categories = db.session.query(
        Category.name,
        func.sum(Transaction.amount).label('total')
    ).join(Transaction).filter(
        Transaction.type == 'Expense',
        Transaction.date >= first_day_of_month
    ).group_by(Category.name).order_by(desc('total')).limit(5).all()
    
    # Account balances
    accounts = Account.query.all()
    
    # Outstanding loans
    outstanding_loans = Loan.query.filter(Loan.status == 'Active').all()
    
    return render_template('reports.html',
                         monthly_income=monthly_income,
                         monthly_expenses=monthly_expenses,
                         top_categories=top_categories,
                         accounts=accounts,
                         outstanding_loans=outstanding_loans)

@main_bp.route('/api/chart_data')
def chart_data():
    """API endpoint for chart data"""
    # This is already implemented in the dashboard
    return jsonify({'message': 'Chart data endpoint'})