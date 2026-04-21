class AlphaVantageAPIError(RuntimeError):
    """Base error for Alpha Vantage integration failures."""


class AlphaVantageRateLimitError(AlphaVantageAPIError):
    """Raised when Alpha Vantage request limits are exceeded."""


class AlphaVantageResponseError(AlphaVantageAPIError):
    """Raised when Alpha Vantage returns malformed or error payloads."""
