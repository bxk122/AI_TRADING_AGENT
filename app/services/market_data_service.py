from typing import Literal

from app.integrations.alphavantage import AlphaVantageClient, DailyBar, GlobalQuote


class MarketDataService:
    """Service layer for market data used by trading workflows."""

    def __init__(self, client: AlphaVantageClient | None = None) -> None:
        self.client = client or AlphaVantageClient()

    def get_quote(self, symbol: str) -> GlobalQuote:
        return self.client.get_global_quote(symbol)

    def get_latest_price(self, symbol: str) -> float:
        quote = self.get_quote(symbol)
        return quote.price

    def get_daily_bars(
        self, symbol: str, *, output_size: Literal["compact", "full"] = "compact"
    ) -> list[DailyBar]:
        return self.client.get_daily_time_series(symbol, output_size=output_size)
