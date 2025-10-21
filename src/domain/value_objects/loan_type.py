"""
Loan Type Value Object - Enum representing loan types
"""
from enum import Enum


class LoanType(Enum):
    """
    Enum đại diện cho loại khoản vay.
    """
    
    LOAN = "Loan"          # Vay tiền (nợ người khác)
    LENDING = "Lending"    # Cho vay (người khác nợ mình)
    
    @classmethod
    def from_string(cls, type_str: str) -> 'LoanType':
        """Tạo LoanType từ string"""
        for loan_type in cls:
            if loan_type.value.lower() == type_str.lower():
                return loan_type
        raise ValueError(f"Invalid loan type: {type_str}")
    
    def __str__(self) -> str:
        return self.value
    
    def __repr__(self) -> str:
        return f"LoanType.{self.name}"
    
    def is_loan(self) -> bool:
        """Kiểm tra có phải vay tiền không"""
        return self == LoanType.LOAN
    
    def is_lending(self) -> bool:
        """Kiểm tra có phải cho vay không"""
        return self == LoanType.LENDING



