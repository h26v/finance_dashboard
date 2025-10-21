"""
Category Repository Interface
"""
from abc import ABC, abstractmethod
from typing import Optional, List
from ..models import Category
from ..value_objects import TransactionType


class ICategoryRepository(ABC):
    """
    Interface cho Category Repository.
    """
    
    @abstractmethod
    def find_by_id(self, category_id: int) -> Optional[Category]:
        """Tìm category theo ID"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Category]:
        """Lấy tất cả categories"""
        pass
    
    @abstractmethod
    def find_by_name(self, name: str) -> Optional[Category]:
        """
        Tìm category theo tên.
        
        Args:
            name: Tên category
            
        Returns:
            Category nếu tìm thấy
        """
        pass
    
    @abstractmethod
    def find_by_type(self, transaction_type: TransactionType) -> List[Category]:
        """
        Tìm categories theo loại transaction.
        
        Args:
            transaction_type: Loại transaction
            
        Returns:
            List categories
        """
        pass
    
    @abstractmethod
    def save(self, category: Category) -> Category:
        """Lưu category"""
        pass
    
    @abstractmethod
    def delete(self, category: Category) -> None:
        """Xóa category"""
        pass
    
    @abstractmethod
    def exists(self, category_id: int) -> bool:
        """Kiểm tra category có tồn tại không"""
        pass
    
    @abstractmethod
    def exists_by_name(self, name: str) -> bool:
        """Kiểm tra category có tồn tại theo tên không"""
        pass



