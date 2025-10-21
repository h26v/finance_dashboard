"""
Category Entity - Domain Model cho danh mục giao dịch
"""
from typing import Optional
from ..value_objects import TransactionType
from ..exceptions import EmptyFieldError


class Category:
    """
    Category Entity - Danh mục giao dịch (Thu nhập/Chi tiêu)
    
    Simple Entity với ít business logic.
    """
    
    def __init__(
        self,
        category_id: Optional[int],
        name: str,
        transaction_type: TransactionType
    ):
        """
        Khởi tạo Category
        
        Args:
            category_id: ID của category
            name: Tên danh mục
            transaction_type: Loại giao dịch (Income/Expense)
        """
        if not name or not name.strip():
            raise EmptyFieldError('name')
        
        self._id = category_id
        self._name = name.strip()
        self._type = transaction_type
    
    @property
    def id(self) -> Optional[int]:
        """Category ID"""
        return self._id
    
    @property
    def name(self) -> str:
        """Tên danh mục"""
        return self._name
    
    @property
    def transaction_type(self) -> TransactionType:
        """Loại giao dịch"""
        return self._type
    
    @property
    def type(self) -> str:
        """Loại giao dịch dưới dạng string (để dùng trong template)"""
        return self._type.value
    
    def update_name(self, new_name: str) -> None:
        """Cập nhật tên danh mục"""
        if not new_name or not new_name.strip():
            raise EmptyFieldError('name')
        self._name = new_name.strip()
    
    def is_income_category(self) -> bool:
        """Kiểm tra có phải danh mục thu nhập không"""
        return self._type.is_income()
    
    def is_expense_category(self) -> bool:
        """Kiểm tra có phải danh mục chi tiêu không"""
        return self._type.is_expense()
    
    @classmethod
    def create(cls, name: str, transaction_type: TransactionType) -> 'Category':
        """Factory method tạo Category mới"""
        return cls(
            category_id=None,
            name=name,
            transaction_type=transaction_type
        )
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Category):
            return False
        if self._id is None or other._id is None:
            return False
        return self._id == other._id
    
    def __hash__(self) -> int:
        if self._id is None:
            return hash(id(self))
        return hash(self._id)
    
    def __repr__(self) -> str:
        return f"Category(id={self._id}, name='{self._name}', type={self._type})"
    
    def __str__(self) -> str:
        return f"{self._name} ({self._type})"



