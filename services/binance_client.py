from __future__ import annotations

import hashlib
import hmac
import time
from decimal import Decimal, InvalidOperation
from typing import Any
from urllib.parse import urlencode

import requests

from config import config


class BinanceClient:
    def __init__(
        self,
        base_url: str,
        timeout_sec: int,
        api_key: str = "",
        api_secret: str = "",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec
        self.api_key = api_key
        self.api_secret = api_secret

    @staticmethod
    def safe_decimal(value: str | None) -> float | None:
        if value is None:
            return None
        try:
            return float(Decimal(value))
        except (InvalidOperation, ValueError):
            return None

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> Any:
        payload = dict(params or {})
        headers: dict[str, str] = {}

        if signed:
            if not self.api_key or not self.api_secret:
                raise ValueError("Missing BINANCE_API_KEY or BINANCE_API_SECRET.")
            payload["timestamp"] = int(time.time() * 1000)
            query_string = urlencode(payload, doseq=True)
            signature = hmac.new(
                self.api_secret.encode("utf-8"),
                query_string.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
            payload["signature"] = signature
            headers["X-MBX-APIKEY"] = self.api_key

        response = requests.request(
            method=method.upper(),
            url=f"{self.base_url}{path}",
            params=payload,
            headers=headers,
            timeout=self.timeout_sec,
        )
        response.raise_for_status()
        return response.json()

    def fetch_market_snapshot(self, symbol: str) -> dict[str, Any]:
        price = self._request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})
        stats_24h = self._request("GET", "/fapi/v1/ticker/24hr", {"symbol": symbol})
        order_book = self._request("GET", "/fapi/v1/depth", {"symbol": symbol, "limit": 10})
        recent_trades = self._request("GET", "/fapi/v1/trades", {"symbol": symbol, "limit": 20})

        return {
            "symbol": symbol,
            "price": {"last_price": self.safe_decimal(price.get("price"))},
            "stats_24h": {
                "price_change": self.safe_decimal(stats_24h.get("priceChange")),
                "price_change_percent": self.safe_decimal(stats_24h.get("priceChangePercent")),
                "high_price": self.safe_decimal(stats_24h.get("highPrice")),
                "low_price": self.safe_decimal(stats_24h.get("lowPrice")),
                "volume": self.safe_decimal(stats_24h.get("volume")),
                "quote_volume": self.safe_decimal(stats_24h.get("quoteVolume")),
            },
            "order_book": {
                "last_update_id": order_book.get("lastUpdateId"),
                "bids": [
                    {"price": self.safe_decimal(bid[0]), "qty": self.safe_decimal(bid[1])}
                    for bid in order_book.get("bids", [])
                ],
                "asks": [
                    {"price": self.safe_decimal(ask[0]), "qty": self.safe_decimal(ask[1])}
                    for ask in order_book.get("asks", [])
                ],
            },
            "recent_trades": [
                {
                    "id": trade.get("id"),
                    "price": self.safe_decimal(trade.get("price")),
                    "qty": self.safe_decimal(trade.get("qty")),
                    "side": "SELL" if trade.get("isBuyerMaker") else "BUY",
                    "timestamp": trade.get("time"),
                }
                for trade in recent_trades
            ],
        }

    def place_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        time_in_force: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": f"{quantity:.8f}".rstrip("0").rstrip("."),
            "recvWindow": 5000,
        }
        if price is not None:
            params["price"] = f"{price:.8f}".rstrip("0").rstrip(".")
        if time_in_force:
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)


client = BinanceClient(
    base_url=config.binance_base_url,
    timeout_sec=config.request_timeout_sec,
    api_key=config.binance_api_key,
    api_secret=config.binance_api_secret,
)
