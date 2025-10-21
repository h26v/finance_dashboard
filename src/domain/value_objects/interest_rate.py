"""
Interest Rate Value Object - Immutable representation of interest rates
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import Union
from ..exceptions import InvalidInterestRateError


class InterestRate:
    """
    Value Object đại diện cho lãi suất.
    
    Immutable và self-validating.
    Lãi suất được lưu dưới dạng % (0-100)
    """
    
    MIN_RATE = Decimal('0')
    MAX_RATE = Decimal('100')
    
    def __init__(self, rate: Union[float, int, Decimal, str]):
        """
        Khởi tạo InterestRate
        
        Args:
            rate: Lãi suất (%) - phải từ 0 đến 100
            
        Raises:
            InvalidInterestRateError: Nếu rate không hợp lệ
        """
        try:
            if isinstance(rate, str):
                self._rate = Decimal(rate)
            elif isinstance(rate, (int, float)):
                self._rate = Decimal(str(rate))
            elif isinstance(rate, Decimal):
                self._rate = rate
            else:
                raise InvalidInterestRateError(rate)
            
            # Round to 2 decimal places
            self._rate = self._rate.quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP
            )
            
            # Validate range
            if not (self.MIN_RATE <= self._rate <= self.MAX_RATE):
                raise InvalidInterestRateError(rate)
                
        except (ValueError, TypeError) as e:
            raise InvalidInterestRateError(rate) from e
    
    @property
    def rate(self) -> Decimal:
        """Trả về lãi suất dưới dạng Decimal (%))"""
        return self._rate
    
    @property
    def value(self) -> float:
        """Trả về lãi suất dưới dạng float (%)"""
        return float(self._rate)
    
    @property
    def as_decimal(self) -> Decimal:
        """Trả về lãi suất dưới dạng decimal (chia 100)"""
        return self._rate / Decimal('100')
    
    def is_zero(self) -> bool:
        """Kiểm tra lãi suất = 0"""
        return self._rate == 0
    
    def is_positive(self) -> bool:
        """Kiểm tra lãi suất > 0"""
        return self._rate > 0
    
    # Equality
    def __eq__(self, other) -> bool:
        if not isinstance(other, InterestRate):
            return False
        return self._rate == other._rate
    
    def __ne__(self, other) -> bool:
        return not self.__eq__(other)
    
    def __hash__(self) -> int:
        return hash(self._rate)
    
    # String representation
    def __str__(self) -> str:
        return f"{self._rate}%"
    
    def __repr__(self) -> str:
        return f"InterestRate({self._rate})"
    
    @classmethod
    def zero(cls) -> 'InterestRate':
        """Factory method cho lãi suất 0%"""
        return cls(0)
    
    @classmethod
    def from_decimal(cls, decimal_rate: Decimal) -> 'InterestRate':
        """
        Factory method từ decimal rate (0.05 = 5%)
        
        Args:
            decimal_rate: Lãi suất dạng decimal (0.05 = 5%)
        """
        return cls(decimal_rate * 100)



