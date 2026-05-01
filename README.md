# Binance Futures Testnet Training Bot (Python)

This project now includes both:

- A market dashboard for BTCUSDT testnet data
- A backend training bot API that can place testnet futures orders

Reference page:
`https://testnet.binancefuture.com/en/futures/BTCUSDT`

## What is implemented

- Correct market data retrieval (price, 24h stats, depth, trades)
- Signed order placement endpoint (`POST /api/order`) for testnet
- Validation and risk controls (`MAX_ORDER_QTY`, side/type checks, numeric checks)
- Structured logging with clear operational messages
- Clear setup and run instructions

## Tech stack

- Python 3.10+
- Flask
- Requests
- python-dotenv
- Vanilla HTML/CSS/JS

## Project structure

- `app.py` - Flask routes and API handlers
- `config.py` - environment-based configuration
- `logger_config.py` - logging setup
- `services/binance_client.py` - Binance REST + signed requests
- `services/training_bot.py` - payload validation and guardrails
- `templates/`, `static/` - dashboard UI

## Setup

Create `.env` in project root:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
DEFAULT_SYMBOL=BTCUSDT
MAX_ORDER_QTY=0.02
REQUEST_TIMEOUT_SEC=10
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=1
```

Install and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
```

Open:
`http://127.0.0.1:5000`

## API usage

Health check:

```powershell
curl http://127.0.0.1:5000/api/health
```

Get market data:

```powershell
curl http://127.0.0.1:5000/api/market
```

Place a MARKET order:

```powershell
curl -Method POST http://127.0.0.1:5000/api/order `
  -ContentType "application/json" `
  -Body '{"symbol":"BTCUSDT","side":"BUY","type":"MARKET","quantity":0.001}'
```

Place a LIMIT order:

```powershell
curl -Method POST http://127.0.0.1:5000/api/order `
  -ContentType "application/json" `
  -Body '{"symbol":"BTCUSDT","side":"SELL","type":"LIMIT","quantity":0.001,"price":90000,"timeInForce":"GTC"}'
```

## Validation and safety

- Rejects invalid `side`, `type`, `timeInForce`
- Rejects missing or non-numeric `quantity`
- Rejects `LIMIT` orders without valid `price`
- Enforces `MAX_ORDER_QTY` to reduce testnet risk
- Returns clear error objects (`validation_error`, `exchange_error`, `network_error`)

## Logging

- Uses timestamped structured logs:
  - market fetch failures
  - order placement success with order id/status
  - exchange/network failures

## Notes

- This is for Binance **testnet** only.
- Do not reuse testnet secrets in production.
