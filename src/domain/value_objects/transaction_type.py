"""
Transaction Type Value Object - Enum representing transaction types
"""
from enum import Enum


class TransactionType(Enum):
    """
    Enum đại diện cho loại giao dịch.
    """
    
    INCOME = "Income"
    EXPENSE = "Expense"
    TRANSFER = "Transfer"
    
    @classmethod
    def from_string(cls, type_str: str) -> 'TransactionType':
        """Tạo TransactionType từ string"""
        for trans_type in cls:
            if trans_type.value.lower() == type_str.lower():
                return trans_type
        raise ValueError(f"Invalid transaction type: {type_str}")
    
    def __str__(self) -> str:
        return self.value
    
    def __repr__(self) -> str:
        return f"TransactionType.{self.name}"
    
    def is_income(self) -> bool:
        """Kiểm tra có phải thu nhập không"""
        return self == TransactionType.INCOME
    
    def is_expense(self) -> bool:
        """Kiểm tra có phải chi tiêu không"""
        return self == TransactionType.EXPENSE
    
    def is_transfer(self) -> bool:
        """Kiểm tra có phải chuyển khoản không"""
        return self == TransactionType.TRANSFER



