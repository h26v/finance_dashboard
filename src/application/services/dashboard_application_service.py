"""
Dashboard Application Service - Use Cases cho Dashboard
"""
from typing import Dict, List
from datetime import datetime, timedelta
from src.domain.repositories import IAccountRepository, ITransactionRepository, ILoanRepository
from src.domain.value_objects import Money


class DashboardApplicationService:
    """Application Service cho Dashboard - chỉ orchestration"""
    
    def __init__(
        self,
        account_repo: IAccountRepository,
        transaction_repo: ITransactionRepository,
        loan_repo: ILoanRepository
    ):
        self._account_repo = account_repo
        self._transaction_repo = transaction_repo
        self._loan_repo = loan_repo
    
    def get_summary_stats(self) -> Dict:
        """Use Case: Lấy thống kê tổng quan"""
        # Total balance
        accounts = self._account_repo.find_all()
        total_balance = Money.zero()
        for acc in accounts:
            total_balance = total_balance.add(acc.balance)
        
        # Recent transactions with account info
        recent_transactions = self._enrich_transactions_with_account_info(
            self._transaction_repo.find_recent(limit=10)
        )
        
        # Active loans
        active_loans = self._loan_repo.find_active_loans()
        
        return {
            'total_balance': total_balance.value,
            'account_count': len(accounts),
            'recent_transactions': recent_transactions,
            'active_loan_count': len(active_loans)
        }
    
    def get_recent_transactions(self, limit: int = 5) -> List:
        """Use Case: Lấy giao dịch gần đây với thông tin account"""
        transactions = self._transaction_repo.find_recent(limit)
        return self._enrich_transactions_with_account_info(transactions)
    
    def _enrich_transactions_with_account_info(self, transactions: List) -> List[Dict]:
        """
        Enrich transactions với thông tin account name.
        Tạo DTO cho presentation layer.
        
        Args:
            transactions: List các Transaction domain models
            
        Returns:
            List các dict với thông tin đầy đủ cho template
        """
        enriched = []
        for tx in transactions:
            account = self._account_repo.find_by_id(tx.account_id)
            enriched.append({
                'id': tx.id,
                'type': tx.transaction_type.value,
                'amount': tx.amount.value,
                'date': tx.date,
                'description': tx.description,
                'account_id': tx.account_id,
                'account_name': account.name if account else 'Unknown',
                'category_id': tx.category_id
            })
        return enriched

    def get_loan_reminders(self, reminder_days: int = 7) -> Dict[str, List[Dict]]:
        """
        Use Case: Lấy danh sách khoản nợ cần nhắc nhở.
        - overdue: đã quá hạn (due_date < hôm nay) và còn nợ, trạng thái đang Active
        - due_soon: sắp đến hạn trong reminder_days ngày tới (bao gồm hôm nay)

        Args:
            reminder_days: số ngày nhắc trước hạn

        Returns:
            Dict với 2 keys: 'overdue' và 'due_soon', mỗi phần tử là list các loan DTO
        """
        now = datetime.now()
        upcoming_threshold = now + timedelta(days=reminder_days)

        loans = self._loan_repo.find_active_loans()

        overdue: List[Dict] = []
        due_soon: List[Dict] = []

        # Primary path: domain repository
        if loans:
            for loan in loans:
                remaining = loan.calculate_remaining_amount()
                if remaining.is_zero():
                    continue

                days_to_due = (loan.due_date - now).days
                dto = {
                    'id': loan.id,
                    'type': loan.loan_type.value,
                    'person_name': loan.person_name,
                    'due_date': loan.due_date,
                    'days_to_due': days_to_due,
                    'remaining_amount': remaining.value,
                }

                if loan.due_date < now:
                    overdue.append(dto)
                elif now <= loan.due_date <= upcoming_threshold:
                    due_soon.append(dto)
        else:
            # Fallback path: use legacy SQLAlchemy models where current UI writes data
            try:
                from flask import session  # import here to avoid circulars in some contexts
                from src.models import Loan as LegacyLoan, db as legacy_db  # noqa: WPS433
                uid = session.get('user_id')
                if uid is None:
                    return {'overdue': [], 'due_soon': []}
                legacy_loans = LegacyLoan.query.filter(
                    LegacyLoan.status == 'Active',
                    LegacyLoan.user_id == uid
                ).all()
                for l in legacy_loans:
                    remaining_float = l.calculate_remaining_amount()
                    if remaining_float <= 0:
                        continue
                    days_to_due = (l.due_date - now).days
                    dto = {
                        'id': l.id,
                        'type': l.type,
                        'person_name': l.person_name,
                        'due_date': l.due_date,
                        'days_to_due': days_to_due,
                        'remaining_amount': float(remaining_float),
                    }
                    if l.due_date < now:
                        overdue.append(dto)
                    elif now <= l.due_date <= upcoming_threshold:
                        due_soon.append(dto)
            except Exception:
                # If legacy model not available, just return empty lists
                pass

        # Sort for better UX
        overdue.sort(key=lambda x: x['days_to_due'])  # most overdue first (more negative)
        due_soon.sort(key=lambda x: x['days_to_due'])  # sooner first

        return {
            'overdue': overdue,
            'due_soon': due_soon,
        }



