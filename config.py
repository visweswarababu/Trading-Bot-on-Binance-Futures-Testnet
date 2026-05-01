from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = int(os.getenv("APP_PORT", "5000"))
    debug: bool = os.getenv("FLASK_DEBUG", "1") == "1"
    default_symbol: str = os.getenv("DEFAULT_SYMBOL", "BTCUSDT").upper()
    request_timeout_sec: int = int(os.getenv("REQUEST_TIMEOUT_SEC", "10"))
    binance_base_url: str = os.getenv(
        "BINANCE_BASE_URL",
        "https://testnet.binancefuture.com",
    ).rstrip("/")
    binance_api_key: str = os.getenv("BINANCE_API_KEY", "")
    binance_api_secret: str = os.getenv("BINANCE_API_SECRET", "")
    max_order_qty: float = float(os.getenv("MAX_ORDER_QTY", "0.02"))


config = AppConfig()
