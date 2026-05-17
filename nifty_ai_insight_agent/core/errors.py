class AgentError(Exception):
    """Base exception for domain-specific agent failures."""


class DataValidationError(AgentError):
    """Raised when stock data is missing required fields or has invalid values."""


class MarketDataError(AgentError):
    """Raised when live market data cannot be loaded."""

