"""
Account Repository Interface
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from ..models import Account
from ..value_objects import AccountType


class IAccountRepository(ABC):
    """
    Interface cho Account Repository.
    
    Định nghĩa các operations cho Account persistence.
    Infrastructure layer sẽ implement interface này.
    """
    
    @abstractmethod
    def find_by_id(self, account_id: int) -> Optional[Account]:
        """
        Tìm account theo ID.
        
        Args:
            account_id: ID của account
            
        Returns:
            Account nếu tìm thấy, None nếu không
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[Account]:
        """
        Lấy tất cả accounts.
        
        Returns:
            List các Account
        """
        pass
    
    @abstractmethod
    def find_by_type(self, account_type: AccountType) -> List[Account]:
        """
        Tìm accounts theo loại.
        
        Args:
            account_type: Loại tài khoản
            
        Returns:
            List các Account
        """
        pass
    
    @abstractmethod
    def save(self, account: Account) -> Account:
        """
        Lưu account (insert hoặc update).
        
        Args:
            account: Account cần lưu
            
        Returns:
            Account đã được persist (có ID)
        """
        pass
    
    @abstractmethod
    def delete(self, account: Account) -> None:
        """
        Xóa account.
        
        Args:
            account: Account cần xóa
        """
        pass
    
    @abstractmethod
    def exists(self, account_id: int) -> bool:
        """
        Kiểm tra account có tồn tại không.
        
        Args:
            account_id: ID cần kiểm tra
            
        Returns:
            True nếu tồn tại, False nếu không
        """
        pass
    
    @abstractmethod
    def count(self) -> int:
        """
        Đếm số lượng accounts.
        
        Returns:
            Số lượng accounts
        """
        pass



