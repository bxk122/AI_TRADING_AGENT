from app.integrations.alphavantage.schemas import GlobalQuote
from app.services.market_data_service import MarketDataService


class _FakeAlphaVantageClient:
    def get_global_quote(self, symbol: str) -> GlobalQuote:
        return GlobalQuote(
            symbol=symbol,
            price=123.45,
            open=122.0,
            high=125.0,
            low=121.5,
            previous_close=122.8,
            volume=1200000,
            latest_trading_day=None,
            change=0.65,
            change_percent="0.53%",
        )

    def get_daily_time_series(self, symbol: str, *, output_size: str = "compact") -> list:
        return []


def test_market_data_service_get_latest_price() -> None:
    service = MarketDataService(client=_FakeAlphaVantageClient())

    latest_price = service.get_latest_price("AAPL")

    assert latest_price == 123.45
