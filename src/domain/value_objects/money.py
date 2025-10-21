"""
Money Value Object - Immutable representation of monetary amounts
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import Union
from ..exceptions import InvalidAmountError


class Money:
    """
    Value Object đại diện cho tiền tệ.
    
    Immutable: Mọi operation đều trả về Money object mới.
    Self-validating: Validate ngay khi khởi tạo.
    """
    
    def __init__(self, amount: Union[float, int, Decimal, str]):
        """
        Khởi tạo Money với validation
        
        Args:
            amount: Số tiền (float, int, Decimal, hoặc string)
            
        Raises:
            InvalidAmountError: Nếu amount không hợp lệ
        """
        try:
            # Convert to Decimal for precision
            if isinstance(amount, str):
                self._amount = Decimal(amount)
            elif isinstance(amount, (int, float)):
                self._amount = Decimal(str(amount))
            elif isinstance(amount, Decimal):
                self._amount = amount
            else:
                raise InvalidAmountError(amount)
            
            # Round to 2 decimal places
            self._amount = self._amount.quantize(
                Decimal('0.01'), 
                rounding=ROUND_HALF_UP
            )
            
        except (ValueError, TypeError) as e:
            raise InvalidAmountError(amount) from e
    
    @property
    def amount(self) -> Decimal:
        """Trả về giá trị Decimal"""
        return self._amount
    
    @property
    def value(self) -> float:
        """Trả về giá trị float (để compatibility với UI)"""
        return float(self._amount)
    
    def is_positive(self) -> bool:
        """Kiểm tra số tiền dương"""
        return self._amount > 0
    
    def is_negative(self) -> bool:
        """Kiểm tra số tiền âm"""
        return self._amount < 0
    
    def is_zero(self) -> bool:
        """Kiểm tra bằng 0"""
        return self._amount == 0
    
    def is_non_negative(self) -> bool:
        """Kiểm tra không âm"""
        return self._amount >= 0
    
    def is_greater_than(self, other: 'Money') -> bool:
        """So sánh lớn hơn"""
        return self._amount > other._amount
    
    def is_less_than(self, other: 'Money') -> bool:
        """So sánh nhỏ hơn"""
        return self._amount < other._amount
    
    def is_greater_or_equal(self, other: 'Money') -> bool:
        """So sánh lớn hơn hoặc bằng"""
        return self._amount >= other._amount
    
    def is_less_or_equal(self, other: 'Money') -> bool:
        """So sánh nhỏ hơn hoặc bằng"""
        return self._amount <= other._amount
    
    def add(self, other: 'Money') -> 'Money':
        """
        Cộng tiền (Immutable)
        
        Returns:
            Money object mới với tổng
        """
        return Money(self._amount + other._amount)
    
    def subtract(self, other: 'Money') -> 'Money':
        """
        Trừ tiền (Immutable)
        
        Returns:
            Money object mới với hiệu
        """
        return Money(self._amount - other._amount)
    
    def multiply(self, multiplier: Union[int, float, Decimal]) -> 'Money':
        """
        Nhân với số (Immutable)
        
        Returns:
            Money object mới
        """
        return Money(self._amount * Decimal(str(multiplier)))
    
    def divide(self, divisor: Union[int, float, Decimal]) -> 'Money':
        """
        Chia cho số (Immutable)
        
        Returns:
            Money object mới
        """
        if divisor == 0:
            raise InvalidAmountError("Cannot divide by zero")
        return Money(self._amount / Decimal(str(divisor)))
    
    def negate(self) -> 'Money':
        """Đảo dấu (Immutable)"""
        return Money(-self._amount)
    
    def abs(self) -> 'Money':
        """Giá trị tuyệt đối (Immutable)"""
        return Money(abs(self._amount))
    
    # Equality and Comparison
    def __eq__(self, other) -> bool:
        if not isinstance(other, Money):
            return False
        return self._amount == other._amount
    
    def __ne__(self, other) -> bool:
        return not self.__eq__(other)
    
    def __lt__(self, other: 'Money') -> bool:
        return self._amount < other._amount
    
    def __le__(self, other: 'Money') -> bool:
        return self._amount <= other._amount
    
    def __gt__(self, other: 'Money') -> bool:
        return self._amount > other._amount
    
    def __ge__(self, other: 'Money') -> bool:
        return self._amount >= other._amount
    
    def __hash__(self) -> int:
        return hash(self._amount)
    
    # String representation
    def __str__(self) -> str:
        return f"{self._amount:,.2f}"
    
    def __repr__(self) -> str:
        return f"Money({self._amount})"
    
    def __format__(self, format_spec: str) -> str:
        """
        Format Money object theo format specification
        
        Args:
            format_spec: Format string (e.g., ',.2f', ',.0f')
            
        Returns:
            Formatted string
        """
        if not format_spec:
            format_spec = ',.2f'
        return format(float(self._amount), format_spec)
    
    # Arithmetic operators (cho convenience)
    def __add__(self, other: 'Money') -> 'Money':
        return self.add(other)
    
    def __sub__(self, other: 'Money') -> 'Money':
        return self.subtract(other)
    
    def __mul__(self, other: Union[int, float]) -> 'Money':
        return self.multiply(other)
    
    def __truediv__(self, other: Union[int, float]) -> 'Money':
        return self.divide(other)
    
    def __neg__(self) -> 'Money':
        return self.negate()
    
    def __abs__(self) -> 'Money':
        return self.abs()
    
    @classmethod
    def zero(cls) -> 'Money':
        """Factory method cho Money = 0"""
        return cls(0)
    
    @classmethod
    def from_float(cls, amount: float) -> 'Money':
        """Factory method từ float"""
        return cls(amount)
    
    @classmethod
    def from_string(cls, amount: str) -> 'Money':
        """Factory method từ string"""
        return cls(amount)



