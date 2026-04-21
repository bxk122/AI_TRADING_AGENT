from collections.abc import Mapping
from typing import Any, Literal

import httpx

from app.core.config import settings
from app.integrations.alphavantage.errors import (
    AlphaVantageAPIError,
    AlphaVantageRateLimitError,
    AlphaVantageResponseError,
)
from app.integrations.alphavantage.mappers import map_daily_time_series, map_global_quote
from app.integrations.alphavantage.schemas import DailyBar, GlobalQuote


class AlphaVantageClient:
    """HTTP client wrapper for Alpha Vantage market data endpoints."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float = 10.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        resolved_api_key = api_key
        if resolved_api_key is None and settings.alphavantage_api_key is not None:
            resolved_api_key = settings.alphavantage_api_key.get_secret_value()
        if not resolved_api_key:
            raise ValueError(
                "ALPHAVANTAGE_API_KEY is not configured. Set it in environment or .env before using AlphaVantageClient."
            )

        self.api_key = resolved_api_key
        self.base_url = base_url or settings.alphavantage_base_url
        self.timeout = timeout
        self._http_client = http_client or httpx.Client(timeout=timeout)
        self._owns_http_client = http_client is None

    def close(self) -> None:
        if self._owns_http_client:
            self._http_client.close()

    def __enter__(self) -> "AlphaVantageClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def get_global_quote(self, symbol: str) -> GlobalQuote:
        payload = self._request(function="GLOBAL_QUOTE", symbol=symbol.upper())
        return map_global_quote(payload)

    def get_daily_time_series(
        self, symbol: str, *, output_size: Literal["compact", "full"] = "compact"
    ) -> list[DailyBar]:
        payload = self._request(
            function="TIME_SERIES_DAILY",
            symbol=symbol.upper(),
            outputsize=output_size,
        )
        return map_daily_time_series(payload, symbol.upper())

    def _request(self, *, function: str, **params: str) -> dict[str, Any]:
        query: dict[str, str] = {
            "function": function,
            "apikey": self.api_key,
        }
        query.update(params)
        try:
            response = self._http_client.get(self.base_url, params=query)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise AlphaVantageAPIError("Failed to call Alpha Vantage API.") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise AlphaVantageResponseError(
                "Alpha Vantage response is not valid JSON."
            ) from exc

        if not isinstance(payload, dict):
            raise AlphaVantageResponseError(
                "Alpha Vantage response payload must be a JSON object."
            )

        self._raise_for_payload_errors(payload)
        return payload

    def _raise_for_payload_errors(self, payload: Mapping[str, Any]) -> None:
        error_message = payload.get("Error Message")
        if isinstance(error_message, str) and error_message.strip():
            raise AlphaVantageResponseError(error_message)

        for key in ("Information", "Note"):
            info = payload.get(key)
            if not isinstance(info, str) or not info.strip():
                continue
            lower_info = info.lower()
            if "call frequency" in lower_info or "rate limit" in lower_info:
                raise AlphaVantageRateLimitError(info)
            raise AlphaVantageResponseError(info)
