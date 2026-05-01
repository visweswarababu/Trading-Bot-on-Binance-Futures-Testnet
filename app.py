from __future__ import annotations

import logging
from datetime import datetime, timezone

import requests
from flask import Flask, jsonify, render_template, request

from config import config
from logger_config import configure_logging
from services.binance_client import client
from services.training_bot import validate_order_payload

configure_logging()
logger = logging.getLogger("training-bot")
app = Flask(__name__)


@app.get("/")
def index() -> str:
    return render_template("index.html", symbol=config.default_symbol)


@app.get("/api/market")
def market_data():
    symbol = request.args.get("symbol", config.default_symbol).upper().strip()
    try:
        snapshot = client.fetch_market_snapshot(symbol)
        snapshot["server_time_utc"] = datetime.now(timezone.utc).isoformat()
        return jsonify(snapshot)
    except requests.RequestException as exc:
        logger.warning("Market fetch failed for %s: %s", symbol, exc)
        return (
            jsonify(
                {
                    "error": "Failed to fetch Binance Futures testnet data.",
                    "detail": str(exc),
                }
            ),
            502,
        )


@app.post("/api/order")
def place_order():
    payload = request.get_json(silent=True) or {}
    try:
        order = validate_order_payload(payload, config.default_symbol)
    except ValueError as exc:
        return jsonify({"error": "validation_error", "detail": str(exc)}), 400

    try:
        response = client.place_order(
            symbol=order.symbol,
            side=order.side,
            order_type=order.order_type,
            quantity=order.quantity,
            price=order.price,
            time_in_force=order.time_in_force,
        )
        logger.info(
            "Order placed: symbol=%s side=%s type=%s qty=%s orderId=%s status=%s",
            order.symbol,
            order.side,
            order.order_type,
            order.quantity,
            response.get("orderId"),
            response.get("status"),
        )
        return jsonify({"ok": True, "exchange_response": response}), 201
    except ValueError as exc:
        return jsonify({"error": "config_error", "detail": str(exc)}), 500
    except requests.HTTPError as exc:
        detail = exc.response.text if exc.response is not None else str(exc)
        logger.warning("Order rejected by exchange: %s", detail)
        return jsonify({"error": "exchange_error", "detail": detail}), 502
    except requests.RequestException as exc:
        logger.warning("Order request failed: %s", exc)
        return jsonify({"error": "network_error", "detail": str(exc)}), 502


@app.get("/api/health")
def health():
    return jsonify(
        {
            "ok": True,
            "default_symbol": config.default_symbol,
            "trading_enabled": bool(config.binance_api_key and config.binance_api_secret),
            "max_order_qty": config.max_order_qty,
        }
    )


if __name__ == "__main__":
    app.run(debug=config.debug, host=config.app_host, port=config.app_port)
