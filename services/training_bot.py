from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from config import config

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
VALID_TIF = {"GTC", "IOC", "FOK"}


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None
    time_in_force: str | None


def validate_order_payload(payload: dict[str, Any], default_symbol: str) -> OrderRequest:
    symbol = str(payload.get("symbol", default_symbol)).upper().strip()
    side = str(payload.get("side", "")).upper().strip()
    order_type = str(payload.get("type", "MARKET")).upper().strip()
    tif_value = payload.get("timeInForce", "GTC")
    time_in_force = str(tif_value).upper().strip() if tif_value is not None else None

    if side not in VALID_SIDES:
        raise ValueError("Invalid side. Use BUY or SELL.")

    if order_type not in VALID_ORDER_TYPES:
        raise ValueError("Invalid type. Use MARKET or LIMIT.")

    quantity_raw = payload.get("quantity")
    if quantity_raw is None:
        raise ValueError("quantity is required.")
    try:
        quantity = float(quantity_raw)
    except (TypeError, ValueError):
        raise ValueError("quantity must be numeric.") from None

    if quantity <= 0:
        raise ValueError("quantity must be greater than zero.")
    if quantity > config.max_order_qty:
        raise ValueError(f"quantity exceeds MAX_ORDER_QTY ({config.max_order_qty}).")

    price_raw = payload.get("price")
    price: float | None = None
    if order_type == "LIMIT":
        if price_raw is None:
            raise ValueError("price is required for LIMIT orders.")
        try:
            price = float(price_raw)
        except (TypeError, ValueError):
            raise ValueError("price must be numeric for LIMIT orders.") from None
        if price <= 0:
            raise ValueError("price must be greater than zero.")
        if time_in_force not in VALID_TIF:
            raise ValueError("Invalid timeInForce. Use GTC, IOC, or FOK.")
    else:
        time_in_force = None

    return OrderRequest(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        time_in_force=time_in_force,
    )
