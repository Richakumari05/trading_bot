# Binance Futures Testnet Trading Bot

A clean, production-structured Python CLI application to place orders on **Binance USDT-M Futures Testnet**.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (auth, signing, HTTP)
│   ├── orders.py          # Order placement logic + response formatting
│   ├── validators.py      # Input validation (all raises ValueError)
│   └── logging_config.py  # Dual-sink logger (file + console)
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created; one log file per run
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone / download

```bash
git clone https://github.com/yourusername/trading-bot.git
cd trading_bot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Testnet API credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in / register with GitHub
3. Navigate to **Account → API Key** and generate a key pair

### 5. Set environment variables

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

> On Windows (PowerShell):
> ```powershell
> $env:BINANCE_API_KEY="your_testnet_api_key"
> $env:BINANCE_API_SECRET="your_testnet_api_secret"
> ```

---

## How to Run

### Place a MARKET order

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
python cli.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3000
```

### Place a STOP_MARKET order (bonus order type)

```bash
python cli.py place --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 85000
```

### View account balances

```bash
python cli.py account
```

### List open orders

```bash
python cli.py orders                    # all open orders
python cli.py orders --symbol BTCUSDT  # filtered by symbol
```

### Interactive guided mode (bonus UX)

```bash
python cli.py interactive
```

Walks you through all required fields step by step with confirmation before sending.

---

## Example Output

```
╔══════════════════════════════════════════════════════╗
║       Binance Futures Testnet Trading Bot            ║
║       USDT-M Perpetuals  |  REST API v1              ║
╚══════════════════════════════════════════════════════╝

┌─────────────────────────────────────┐
│         ORDER REQUEST SUMMARY        │
├─────────────────────────────────────┤
│  Symbol     : BTCUSDT                │
│  Side       : BUY                    │
│  Type       : MARKET                 │
│  Quantity   : 0.01                   │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│         ORDER RESPONSE DETAILS       │
├─────────────────────────────────────┤
│  Order ID   : 4021956823             │
│  Client ID  : web_x1K9mPqr7NtLs4o   │
│  Symbol     : BTCUSDT                │
│  Side       : BUY                    │
│  Type       : MARKET                 │
│  Status     : FILLED                 │
│  Exec Qty   : 0.01                   │
│  Avg Price  : 96284.50               │
│  TIF        : GTC                    │
└─────────────────────────────────────┘

✅  MARKET order placed successfully!
```

---

## Logging

Each run creates a timestamped log file in `logs/`:

```
logs/trading_bot_20250508_110214.log
```

- **Console**: INFO level and above
- **File**: DEBUG level and above (includes full request URLs and response bodies)
- API keys and secrets are **never** logged

Sample log files from real testnet runs are included in `logs/`.

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing/empty API keys | Friendly message + exit(1) |
| Invalid CLI input | `ValueError` caught → clear message + exit(2) |
| Binance API error (e.g. -1121 invalid symbol) | `BinanceAPIError` → code + message + exit(3) |
| Network failure | `ConnectionError` caught → retry hint + exit(4) |
| Unexpected exception | Full traceback to log file, summary to console + exit(99) |

---

## Supported Order Types

| Type | CLI `--type` | Extra flags |
|---|---|---|
| Market | `MARKET` | — |
| Limit | `LIMIT` | `--price` |
| Stop Market | `STOP_MARKET` | `--stop-price` |

---

## Assumptions

- **Testnet only**: Base URL is hardcoded to `https://testnet.binancefuture.com`. Change `TESTNET_BASE_URL` in `client.py` for production.
- **One-way mode**: Orders are placed in `BOTH` position side (default for testnet).
- **No leverage management**: Leverage must be set separately via the testnet UI or an additional API call.
- **Quantity precision**: Passed as-is. Binance will return `-1111` if precision exceeds symbol limits; adjust quantity accordingly.
- **Python 3.9+** required (uses `dict` type hints, `from __future__ import annotations`).

---

## Bonus Features Implemented

- ✅ **STOP_MARKET** order type (third order type beyond MARKET/LIMIT)
- ✅ **Enhanced interactive CLI** with guided prompts and order confirmation step
