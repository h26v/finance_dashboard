"""
Interest Calculator Domain Service - Interest calculation business logic
"""
from datetime import datetime
from decimal import Decimal
from ..value_objects import Money, InterestRate


class InterestCalculator:
    """
    Domain Service để tính lãi suất.
    
    Các công thức tính lãi phức tạp nên tách ra thành Domain Service.
    """
    
    @staticmethod
    def calculate_simple_interest(
        principal: Money,
        rate: InterestRate,
        start_date: datetime,
        end_date: datetime
    ) -> Money:
        """
        Tính lãi đơn (Simple Interest).
        
        Formula: Interest = Principal × Rate × Time
        
        Args:
            principal: Số tiền gốc
            rate: Lãi suất (% per year)
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            Tiền lãi
        """
        if rate.is_zero():
            return Money.zero()
        
        # Tính số năm
        days = (end_date - start_date).days
        years = Decimal(days) / Decimal('365')
        
        # I = P × r × t
        interest = principal.multiply(rate.as_decimal * years)
        
        return interest
    
    @staticmethod
    def calculate_compound_interest(
        principal: Money,
        rate: InterestRate,
        start_date: datetime,
        end_date: datetime,
        compounds_per_year: int = 12
    ) -> Money:
        """
        Tính lãi kép (Compound Interest).
        
        Formula: A = P(1 + r/n)^(nt)
        Where:
            P = principal
            r = annual rate
            n = compounds per year
            t = time in years
        
        Args:
            principal: Số tiền gốc
            rate: Lãi suất (% per year)
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            compounds_per_year: Số lần ghép lãi mỗi năm
            
        Returns:
            Tiền lãi (không bao gồm gốc)
        """
        if rate.is_zero():
            return Money.zero()
        
        # Tính số năm
        days = (end_date - start_date).days
        years = Decimal(days) / Decimal('365')
        
        # A = P(1 + r/n)^(nt)
        r = rate.as_decimal
        n = Decimal(compounds_per_year)
        t = years
        
        # (1 + r/n)
        base = Decimal('1') + (r / n)
        
        # (nt)
        exponent = n * t
        
        # (1 + r/n)^(nt)
        compound_factor = base ** exponent
        
        # A = P × compound_factor
        final_amount = principal.multiply(compound_factor)
        
        # Interest = A - P
        interest = final_amount.subtract(principal)
        
        return interest
    
    @staticmethod
    def calculate_monthly_payment(
        principal: Money,
        annual_rate: InterestRate,
        months: int
    ) -> Money:
        """
        Tính số tiền trả hàng tháng (amortization).
        
        Formula: M = P × [r(1+r)^n] / [(1+r)^n - 1]
        
        Args:
            principal: Số tiền vay
            annual_rate: Lãi suất năm
            months: Số tháng
            
        Returns:
            Số tiền trả mỗi tháng
        """
        if annual_rate.is_zero():
            # Không có lãi, chia đều
            return principal.divide(months)
        
        # Monthly rate
        monthly_rate = annual_rate.as_decimal / Decimal('12')
        
        # (1 + r)^n
        factor = (Decimal('1') + monthly_rate) ** months
        
        # M = P × [r(1+r)^n] / [(1+r)^n - 1]
        numerator = monthly_rate * factor
        denominator = factor - Decimal('1')
        
        monthly_payment = principal.multiply(numerator / denominator)
        
        return monthly_payment
    
    @staticmethod
    def calculate_total_interest_for_period(
        principal: Money,
        rate: InterestRate,
        days: int
    ) -> Money:
        """
        Tính lãi cho một số ngày cụ thể.
        
        Args:
            principal: Số tiền gốc
            rate: Lãi suất năm
            days: Số ngày
            
        Returns:
            Tiền lãi
        """
        if rate.is_zero():
            return Money.zero()
        
        # Tính theo ngày
        daily_rate = rate.as_decimal / Decimal('365')
        interest = principal.multiply(daily_rate * days)
        
        return interest



