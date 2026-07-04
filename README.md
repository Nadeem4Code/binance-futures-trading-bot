# Trading Bot — Binance Futures Testnet (USDT-M)

A simplified CLI trading bot that places **Market**, **Limit**, and
**Stop-Limit (bonus)** orders on the Binance Futures Testnet, with input
validation, structured logging, and clean separation between the API
client, order logic, and CLI layers.

```
trading_bot/
  bot/
    __init__.py
    client.py        # Binance client wrapper (API layer)
    orders.py         # order placement logic
    validators.py      # input validation
    logging_config.py
  logs/
    trading_bot.log   # created automatically on first run
  cli.py               # CLI entry point
  README.md
  requirements.txt
```

## 1. Prerequisites

- Python 3.9+
- A Binance Futures **Testnet** account with API credentials

## 2. Register on Binance Futures Testnet

1. Go to https://testnet.binancefuture.com
2. Log in with a GitHub account (this is how the testnet handles auth)
3. Once logged in, go to **API Key** management and generate a new
   API key + secret
4. Testnet accounts come pre-loaded with test USDT — no real funds are
   ever involved

## 3. Setup

Clone/download this project, then:

```bash
cd trading_bot
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Set your API credentials. Never hard-code them in source — use **one** of
the two options below:

**Option A — `.env` file (recommended)**

Create a file named `.env` in the project root (same folder as `cli.py`):

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

No quotes, no spaces around `=`. The CLI loads this automatically via
`python-dotenv` — no extra steps needed. `.env` is already excluded in
`.gitignore` so it will never be committed to GitHub.

**Option B — shell environment variables**

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

On Windows (PowerShell):

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

## 4. Running the bot

### Market order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

### Stop-Limit order (bonus feature)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.01 --price 61000 --stop-price 60900
```

### CLI options

| Flag               | Required            | Description                                   |
|--------------------|---------------------|------------------------------------------------|
| `--symbol`         | yes                 | Trading pair, e.g. `BTCUSDT`                   |
| `--side`           | yes                 | `BUY` or `SELL`                                |
| `--type`           | yes                 | `MARKET`, `LIMIT`, or `STOP`                   |
| `--quantity`       | yes                 | Order quantity                                 |
| `--price`          | required for LIMIT/STOP | Limit price                              |
| `--stop-price`     | required for STOP   | Stop trigger price                             |
| `--time-in-force`  | no (default `GTC`)  | `GTC`, `IOC`, or `FOK` — LIMIT/STOP orders only |

### Sample output

```
Order Request
-------------
  symbol: BTCUSDT
  side: BUY
  type: MARKET
  quantity: 0.01

Order Response
--------------
  orderId: 123456789
  status: FILLED
  executedQty: 0.01
  avgPrice: 60123.40

✅ Order placed successfully.
```

## 5. Logging

Every API request, response, and error is logged to `logs/trading_bot.log`
(rotated at 2 MB, 3 backups kept) as well as printed to the console. This
gives a full audit trail without needing to re-run orders to see what
happened.

Example log line:

```
2026-07-04 10:12:03 | INFO     | trading_bot | REQUEST -> futures_create_order: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-07-04 10:12:04 | INFO     | trading_bot | RESPONSE <- futures_create_order: {'orderId': 123456789, 'status': 'FILLED', ...}
```

## 6. Error handling

The bot handles and logs three categories of failure without crashing
with a raw traceback:

- **Invalid input** — caught by `bot/validators.py` (e.g. missing price
  for a LIMIT order, non-numeric quantity, invalid side)
- **API errors** — caught around the `futures_create_order` call (e.g.
  insufficient testnet balance, invalid symbol, LOT_SIZE filter violation)
- **Network failures** — caught separately so connectivity issues are
  distinguishable from rejected orders in the log file

## 7. Assumptions

- Credentials are supplied via environment variables rather than a config
  file or CLI flags, to avoid accidentally committing secrets.
- `STOP` orders are implemented as Binance Futures' native `STOP` order
  type (stop-limit: triggers a LIMIT order once `stopPrice` is reached),
  chosen over OCO/TWAP/Grid as the more directly supported bonus feature
  in the futures API.
- Quantity/price precision (`LOT_SIZE` / `PRICE_FILTER`) is enforced by
  Binance itself; if a value doesn't match the symbol's exchange filters,
  the API error is logged and surfaced to the user rather than being
  silently rounded.
- All orders are placed on **USDT-M Futures Testnet** only
  (`https://testnet.binancefuture.com`), never mainnet.

## 8. Project structure rationale

- `bot/client.py` — the only file that talks to Binance. Swapping
  `python-binance` for raw REST calls later only touches this file.
- `bot/orders.py` — builds order-specific parameters; adding a new order
  type (e.g. OCO) means adding one method here.
- `bot/validators.py` — pure functions, easy to unit test independently
  of any network calls.
- `cli.py` — wires everything together and owns all user-facing I/O.
