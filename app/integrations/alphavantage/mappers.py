from datetime import date
from typing import Any

from app.integrations.alphavantage.errors import AlphaVantageResponseError
from app.integrations.alphavantage.schemas import DailyBar, GlobalQuote


def _to_float(value: str | None, field_name: str) -> float:
    if value is None:
        raise AlphaVantageResponseError(f"Missing required field '{field_name}'.")
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise AlphaVantageResponseError(
            f"Invalid float value for '{field_name}': {value}"
        ) from exc


def _to_int(value: str | None, field_name: str) -> int:
    if value is None:
        raise AlphaVantageResponseError(f"Missing required field '{field_name}'.")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise AlphaVantageResponseError(
            f"Invalid integer value for '{field_name}': {value}"
        ) from exc


def map_global_quote(payload: dict[str, Any]) -> GlobalQuote:
    quote = payload.get("Global Quote")
    if not isinstance(quote, dict) or not quote:
        raise AlphaVantageResponseError("Global Quote payload is missing or malformed.")

    latest_trading_day = quote.get("07. latest trading day")
    return GlobalQuote(
        symbol=quote.get("01. symbol", ""),
        open=float(quote["02. open"]) if quote.get("02. open") else None,
        high=float(quote["03. high"]) if quote.get("03. high") else None,
        low=float(quote["04. low"]) if quote.get("04. low") else None,
        price=_to_float(quote.get("05. price"), "05. price"),
        volume=int(quote["06. volume"]) if quote.get("06. volume") else None,
        latest_trading_day=date.fromisoformat(latest_trading_day)
        if latest_trading_day
        else None,
        previous_close=float(quote["08. previous close"])
        if quote.get("08. previous close")
        else None,
        change=float(quote["09. change"]) if quote.get("09. change") else None,
        change_percent=quote.get("10. change percent"),
    )


def map_daily_time_series(payload: dict[str, Any], symbol: str) -> list[DailyBar]:
    series = payload.get("Time Series (Daily)")
    if not isinstance(series, dict) or not series:
        raise AlphaVantageResponseError(
            "Time Series (Daily) payload is missing or malformed."
        )

    bars: list[DailyBar] = []
    for day_str, day_values in series.items():
        if not isinstance(day_values, dict):
            raise AlphaVantageResponseError(
                f"Daily bar payload is malformed for date '{day_str}'."
            )

        bars.append(
            DailyBar(
                symbol=symbol,
                date=date.fromisoformat(day_str),
                open=_to_float(day_values.get("1. open"), "1. open"),
                high=_to_float(day_values.get("2. high"), "2. high"),
                low=_to_float(day_values.get("3. low"), "3. low"),
                close=_to_float(day_values.get("4. close"), "4. close"),
                volume=_to_int(day_values.get("5. volume"), "5. volume"),
            )
        )

    bars.sort(key=lambda bar: bar.date, reverse=True)
    return bars
