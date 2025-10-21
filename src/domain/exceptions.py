"""
Domain Exceptions - Business Rule Violations
"""


class DomainException(Exception):
    """Base exception cho tất cả domain errors"""
    pass


class InvalidAmountError(DomainException):
    """Số tiền không hợp lệ"""
    def __init__(self, amount):
        super().__init__(f"Invalid amount: {amount}")


class InsufficientFundsError(DomainException):
    """Số dư không đủ"""
    def __init__(self, required, available):
        super().__init__(
            f"Insufficient funds: required {required}, available {available}"
        )


class InvalidAccountTypeError(DomainException):
    """Loại tài khoản không hợp lệ"""
    def __init__(self, account_type):
        super().__init__(f"Invalid account type: {account_type}")


class InvalidInterestRateError(DomainException):
    """Lãi suất không hợp lệ"""
    def __init__(self, rate):
        super().__init__(f"Invalid interest rate: {rate}")


class TransferToSameAccountError(DomainException):
    """Chuyển tiền đến cùng tài khoản"""
    def __init__(self):
        super().__init__("Cannot transfer to the same account")


class AccountNotFoundError(DomainException):
    """Không tìm thấy tài khoản"""
    def __init__(self, account_id):
        super().__init__(f"Account not found: {account_id}")


class TransactionNotFoundError(DomainException):
    """Không tìm thấy giao dịch"""
    def __init__(self, transaction_id):
        super().__init__(f"Transaction not found: {transaction_id}")


class LoanNotFoundError(DomainException):
    """Không tìm thấy khoản vay"""
    def __init__(self, loan_id):
        super().__init__(f"Loan not found: {loan_id}")


class InvalidLoanStatusError(DomainException):
    """Trạng thái khoản vay không hợp lệ"""
    def __init__(self, status):
        super().__init__(f"Invalid loan status: {status}")


class LoanAlreadyPaidError(DomainException):
    """Khoản vay đã được thanh toán"""
    def __init__(self, loan_id):
        super().__init__(f"Loan {loan_id} is already paid")


class PaymentExceedsRemainingError(DomainException):
    """Thanh toán vượt quá số nợ còn lại"""
    def __init__(self, payment, remaining):
        super().__init__(
            f"Payment amount {payment} exceeds remaining {remaining}"
        )


class InvalidDateRangeError(DomainException):
    """Khoảng thời gian không hợp lệ"""
    def __init__(self, start_date, end_date):
        super().__init__(
            f"Invalid date range: {start_date} to {end_date}"
        )


class EmptyFieldError(DomainException):
    """Trường bắt buộc bị trống"""
    def __init__(self, field_name):
        super().__init__(f"Field '{field_name}' cannot be empty")



