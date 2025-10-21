"""
Dashboard Application Service - Use Cases cho Dashboard
"""
from typing import Dict, List
from datetime import datetime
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



