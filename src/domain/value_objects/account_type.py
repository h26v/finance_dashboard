"""
Account Type Value Object - Enum representing account types
"""
from enum import Enum
from ..exceptions import InvalidAccountTypeError


class AccountType(Enum):
    """
    Enum đại diện cho các loại tài khoản.
    
    Value Object vì không thể thay đổi và self-validating.
    """
    
    BANK = "Bank"
    CASH = "Cash"
    CREDIT = "Credit"
    E_WALLET = "E-Wallet"
    INVESTMENT = "Investment"
    SAVINGS = "Savings"
    
    @classmethod
    def from_string(cls, type_str: str) -> 'AccountType':
        """
        Tạo AccountType từ string
        
        Args:
            type_str: String đại diện loại tài khoản
            
        Returns:
            AccountType enum
            
        Raises:
            InvalidAccountTypeError: Nếu type không hợp lệ
        """
        try:
            # Case-insensitive matching
            for account_type in cls:
                if account_type.value.lower() == type_str.lower():
                    return account_type
            raise InvalidAccountTypeError(type_str)
        except (AttributeError, KeyError) as e:
            raise InvalidAccountTypeError(type_str) from e
    
    def __str__(self) -> str:
        return self.value
    
    def __repr__(self) -> str:
        return f"AccountType.{self.name}"
    
    @classmethod
    def all_types(cls) -> list:
        """Trả về list tất cả các loại tài khoản"""
        return [t.value for t in cls]
    
    def is_credit(self) -> bool:
        """Kiểm tra có phải tài khoản credit không"""
        return self == AccountType.CREDIT
    
    def is_cash(self) -> bool:
        """Kiểm tra có phải tài khoản tiền mặt không"""
        return self == AccountType.CASH
    
    def is_bank(self) -> bool:
        """Kiểm tra có phải tài khoản ngân hàng không"""
        return self == AccountType.BANK



