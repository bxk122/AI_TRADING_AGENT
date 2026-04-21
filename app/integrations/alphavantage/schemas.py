from datetime import date as Date

from pydantic import BaseModel, ConfigDict, Field


class GlobalQuote(BaseModel):
    """Normalized quote response for a symbol."""

    model_config = ConfigDict(strict=True, extra="forbid")

    symbol: str = Field(description="Ticker symbol.")
    price: float = Field(ge=0.0, description="Latest traded price.")
    open: float | None = Field(default=None, ge=0.0, description="Session open price.")
    high: float | None = Field(default=None, ge=0.0, description="Session high price.")
    low: float | None = Field(default=None, ge=0.0, description="Session low price.")
    previous_close: float | None = Field(
        default=None, ge=0.0, description="Previous session close price."
    )
    volume: int | None = Field(default=None, ge=0, description="Latest reported volume.")
    latest_trading_day: Date | None = Field(
        default=None, description="Date of latest trading session."
    )
    change: float | None = Field(
        default=None, description="Absolute price change from previous close."
    )
    change_percent: str | None = Field(
        default=None, description="Percent change string from API."
    )


class DailyBar(BaseModel):
    """Normalized daily OHLCV bar."""

    model_config = ConfigDict(strict=True, extra="forbid")

    symbol: str = Field(description="Ticker symbol.")
    date: Date = Field(description="Bar date.")
    open: float = Field(ge=0.0, description="Open price.")
    high: float = Field(ge=0.0, description="High price.")
    low: float = Field(ge=0.0, description="Low price.")
    close: float = Field(ge=0.0, description="Close price.")
    volume: int = Field(ge=0, description="Trading volume.")
