"""
Transaction Repository Interface
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime
from ..models import Transaction
from ..value_objects import TransactionType


class ITransactionRepository(ABC):
    """
    Interface cho Transaction Repository.
    """
    
    @abstractmethod
    def find_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """Tìm transaction theo ID"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Transaction]:
        """Lấy tất cả transactions"""
        pass
    
    @abstractmethod
    def find_by_account(self, account_id: int) -> List[Transaction]:
        """
        Tìm transactions theo account.
        
        Args:
            account_id: ID của account
            
        Returns:
            List transactions của account đó
        """
        pass
    
    @abstractmethod
    def find_by_type(self, transaction_type: TransactionType) -> List[Transaction]:
        """
        Tìm transactions theo loại.
        
        Args:
            transaction_type: Loại transaction
            
        Returns:
            List transactions
        """
        pass
    
    @abstractmethod
    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[Transaction]:
        """
        Tìm transactions trong khoảng thời gian.
        
        Args:
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            List transactions
        """
        pass
    
    @abstractmethod
    def find_by_category(self, category_id: int) -> List[Transaction]:
        """
        Tìm transactions theo category.
        
        Args:
            category_id: ID của category
            
        Returns:
            List transactions
        """
        pass
    
    @abstractmethod
    def find_recent(self, limit: int = 10) -> List[Transaction]:
        """
        Lấy transactions gần đây.
        
        Args:
            limit: Số lượng tối đa
            
        Returns:
            List transactions (sorted by date desc)
        """
        pass
    
    @abstractmethod
    def save(self, transaction: Transaction) -> Transaction:
        """Lưu transaction"""
        pass
    
    @abstractmethod
    def delete(self, transaction: Transaction) -> None:
        """Xóa transaction"""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Đếm số lượng transactions"""
        pass



