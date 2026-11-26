class FinanceError(Exception):
    """Base class for all finance errors."""


class InvalidAmountError(FinanceError):
    """Raised when amount/limit is not a positive number."""


class InsufficientFundsError(FinanceError):
    """Raised when an expense would exceed the current balance."""


class CorruptFileError(FinanceError):
    """Raised when a saved JSON file cannot be parsed."""
