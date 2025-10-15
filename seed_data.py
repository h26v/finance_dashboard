from models import db, Account, Category, Transaction
from datetime import datetime, timedelta

def seed_data():
    # Chỉ thêm dữ liệu nếu database trống
    if Account.query.first() is not None:
        return

    print("Seeding database with sample data...")

    # Tạo tài khoản
    acc1 = Account(name='Bank Account', type='Bank', balance=20580.50)
    acc2 = Account(name='Credit Card', type='Credit', balance=4000)
    acc3 = Account(name='Cash', type='Cash', balance=200)

    # Tạo danh mục
    cat_salary = Category(name='Salary', type='Income')
    cat_food = Category(name='Food & Dining', type='Expense')
    cat_transport = Category(name='Transportation', type='Expense')
    cat_shopping = Category(name='Shopping', type='Expense')
    cat_utilities = Category(name='Utilities', type='Expense')
    cat_entertainment = Category(name='Entertainment', type='Expense')
    cat_transfer = Category(name='Transfer', type='Expense')  # For internal transfers
    
    db.session.add_all([acc1, acc2, acc3, cat_salary, cat_food, cat_transport, cat_shopping, cat_utilities, cat_entertainment, cat_transfer])
    db.session.commit()

    # Tạo giao dịch cho 6 tháng gần nhất để có dữ liệu cho biểu đồ
    transactions = []
    
    # Tháng hiện tại
    current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # Tạo dữ liệu cho 6 tháng gần nhất
    for month_offset in range(6):
        month_date = current_month - timedelta(days=month_offset * 30)
        
        # Thu nhập hàng tháng
        salary_date = month_date + timedelta(days=1)
        transactions.append(Transaction(
            type='Income', amount=4200, date=salary_date, 
            description='Salary Payment', account_id=acc1.id, category_id=cat_salary.id
        ))
        
        # Chi tiêu hàng tháng
        transactions.extend([
            Transaction(type='Expense', amount=156.80, date=month_date + timedelta(days=2), 
                      description='Grocery Shopping', account_id=acc2.id, category_id=cat_food.id),
            Transaction(type='Expense', amount=45.20, date=month_date + timedelta(days=3), 
                      description='Gas Station', account_id=acc2.id, category_id=cat_transport.id),
            Transaction(type='Expense', amount=12.50, date=month_date + timedelta(days=4), 
                      description='Coffee Shop', account_id=acc3.id, category_id=cat_food.id),
            Transaction(type='Expense', amount=200, date=month_date + timedelta(days=5), 
                      description='Electricity Bill', account_id=acc1.id, category_id=cat_utilities.id),
            Transaction(type='Expense', amount=890, date=month_date + timedelta(days=10), 
                      description='Shopping', account_id=acc2.id, category_id=cat_shopping.id),
            Transaction(type='Expense', amount=300, date=month_date + timedelta(days=15), 
                      description='Entertainment', account_id=acc1.id, category_id=cat_entertainment.id),
        ])

    db.session.add_all(transactions)
    db.session.commit()
    print("Database seeded!")