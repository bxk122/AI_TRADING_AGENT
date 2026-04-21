from app.integrations.alphavantage.mappers import map_daily_time_series, map_global_quote


def test_map_global_quote() -> None:
    payload = {
        "Global Quote": {
            "01. symbol": "AAPL",
            "02. open": "182.10",
            "03. high": "183.40",
            "04. low": "180.95",
            "05. price": "181.77",
            "06. volume": "42330012",
            "07. latest trading day": "2026-04-20",
            "08. previous close": "182.55",
            "09. change": "-0.78",
            "10. change percent": "-0.4274%",
        }
    }

    quote = map_global_quote(payload)

    assert quote.symbol == "AAPL"
    assert quote.price == 181.77
    assert quote.volume == 42330012


def test_map_daily_time_series_returns_latest_first() -> None:
    payload = {
        "Time Series (Daily)": {
            "2026-04-18": {
                "1. open": "180.00",
                "2. high": "182.00",
                "3. low": "179.00",
                "4. close": "181.50",
                "5. volume": "32100000",
            },
            "2026-04-19": {
                "1. open": "181.50",
                "2. high": "184.00",
                "3. low": "181.00",
                "4. close": "183.20",
                "5. volume": "29800000",
            },
        }
    }

    bars = map_daily_time_series(payload, "AAPL")

    assert len(bars) == 2
    assert bars[0].date.isoformat() == "2026-04-19"
    assert bars[1].date.isoformat() == "2026-04-18"
