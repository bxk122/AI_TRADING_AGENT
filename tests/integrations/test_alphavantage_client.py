import httpx
import pytest

from app.integrations.alphavantage.client import AlphaVantageClient
from app.integrations.alphavantage.errors import AlphaVantageRateLimitError


class _FakeResponse:
    def __init__(self, payload: dict, status_code: int = 200):
        self._payload = payload
        self.status_code = status_code
        self.request = httpx.Request("GET", "https://www.alphavantage.co/query")

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise httpx.HTTPStatusError(
                "Bad response",
                request=self.request,
                response=httpx.Response(status_code=self.status_code, request=self.request),
            )

    def json(self) -> dict:
        return self._payload


class _FakeHTTPClient:
    def __init__(self, payload: dict):
        self.payload = payload
        self.last_url = None
        self.last_params = None

    def get(self, url: str, params: dict) -> _FakeResponse:
        self.last_url = url
        self.last_params = params
        return _FakeResponse(self.payload)

    def close(self) -> None:
        return None


def test_get_global_quote_calls_expected_params() -> None:
    payload = {
        "Global Quote": {
            "01. symbol": "AAPL",
            "05. price": "181.77",
        }
    }
    fake_http = _FakeHTTPClient(payload)
    client = AlphaVantageClient(api_key="test-key", http_client=fake_http)

    quote = client.get_global_quote("aapl")

    assert quote.symbol == "AAPL"
    assert quote.price == 181.77
    assert fake_http.last_params["function"] == "GLOBAL_QUOTE"
    assert fake_http.last_params["symbol"] == "AAPL"
    assert fake_http.last_params["apikey"] == "test-key"


def test_rate_limit_note_raises_error() -> None:
    payload = {
        "Note": "Thank you for using Alpha Vantage! Our standard API call frequency is 25 requests per day."
    }
    fake_http = _FakeHTTPClient(payload)
    client = AlphaVantageClient(api_key="test-key", http_client=fake_http)

    with pytest.raises(AlphaVantageRateLimitError):
        client.get_global_quote("AAPL")
