#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
    python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.01 --price 61000 --stop-price 60900

Credentials are read from environment variables:
    BINANCE_API_KEY
    BINANCE_API_SECRET
"""
import argparse
import logging
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import setup_logging
from bot.orders import OrderManager
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

load_dotenv()  # reads BINANCE_API_KEY / BINANCE_API_SECRET from a .env file, if present
logger = setup_logging(logging.INFO)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="Simplified trading bot for Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument(
        "--side", required=True, type=str.upper, choices=["BUY", "SELL"], help="Order side"
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        type=str.upper,
        choices=["MARKET", "LIMIT", "STOP"],
        help="Order type (STOP = stop-limit, bonus feature)",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, help="Limit price (required for LIMIT/STOP)")
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        required=False,
        help="Stop trigger price (required for STOP orders)",
    )
    parser.add_argument(
        "--time-in-force",
        dest="time_in_force",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time in force for LIMIT/STOP orders (default: GTC)",
    )
    return parser


def print_summary(title: str, data: dict) -> None:
    print(f"\n{title}")
    print("-" * len(title))
    for key, value in data.items():
        print(f"  {key}: {value}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # --- Validate input ---------------------------------------------------
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as e:
        logger.error(f"Input validation failed: {e}")
        print(f"\n❌ Input error: {e}")
        sys.exit(1)

    request_summary = {"symbol": symbol, "side": side, "type": order_type, "quantity": quantity}
    if price is not None:
        request_summary["price"] = price
    if stop_price is not None:
        request_summary["stopPrice"] = stop_price
    print_summary("Order Request", request_summary)

    # --- Credentials --------------------------------------------------------
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        logger.error("Missing API credentials (BINANCE_API_KEY / BINANCE_API_SECRET)")
        print(
            "\n❌ Error: Set the BINANCE_API_KEY and BINANCE_API_SECRET "
            "environment variables before running the bot."
        )
        sys.exit(1)

    # --- Place order ---------------------------------------------------------
    try:
        client = BinanceFuturesClient(api_key, api_secret)
        manager = OrderManager(client)

        if order_type == "MARKET":
            response = manager.place_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            response = manager.place_limit_order(symbol, side, quantity, price, args.time_in_force)
        elif order_type == "STOP":
            response = manager.place_stop_limit_order(
                symbol, side, quantity, price, stop_price, args.time_in_force
            )
        else:  # pragma: no cover - argparse choices already prevent this
            raise ValueError(f"Unsupported order type: {order_type}")

        response_summary = {
            "orderId": response.get("orderId"),
            "status": response.get("status"),
            "executedQty": response.get("executedQty"),
            "avgPrice": response.get("avgPrice", "N/A"),
        }
        print_summary("Order Response", response_summary)
        print("\n✅ Order placed successfully.\n")

    except BinanceClientError as e:
        logger.error(f"Order placement failed: {e}")
        print(f"\n❌ Order failed: {e}\n")
        sys.exit(1)
    except Exception as e:  # safety net for anything unexpected
        logger.error(f"Unexpected error: {e}")
        print(f"\n❌ Unexpected error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
