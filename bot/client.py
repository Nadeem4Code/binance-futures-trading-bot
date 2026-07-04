"""
Binance Futures Testnet API client wrapper.

This is the only module that talks to the Binance API directly. Keeping it
isolated means the CLI and order-logic layers never need to know whether
we're using python-binance, raw REST calls, or a mock in tests.
"""
import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import RequestException

logger = logging.getLogger("trading_bot")

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Wraps any client/API/network error into a single exception type
    that the CLI layer can catch."""


class BinanceFuturesClient:
    """Thin wrapper around python-binance's Client, pinned to the
    USDT-M Futures Testnet."""

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BinanceClientError("API key and secret must be provided")

        try:
            self.client = Client(api_key, api_secret, testnet=True)
            # python-binance's testnet flag already points spot endpoints
            # at testnet; the futures endpoint must be set explicitly.
            self.client.FUTURES_URL = f"{FUTURES_TESTNET_BASE_URL}/fapi"
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {e}")
            raise BinanceClientError(f"Could not initialize client: {e}") from e

    def place_order(self, **params) -> dict:
        """Send an order to the futures_create_order endpoint.

        ``params`` are passed straight through (symbol, side, type,
        quantity, price, timeInForce, stopPrice, etc.) so this method stays
        generic across order types.
        """
        try:
            logger.info(f"REQUEST -> futures_create_order: {params}")
            order = self.client.futures_create_order(**params)
            logger.info(f"RESPONSE <- futures_create_order: {order}")
            return order

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(f"Binance API rejected the order: {e}")
            raise BinanceClientError(f"Binance API error: {e}") from e

        except RequestException as e:
            logger.error(f"Network error while placing order: {e}")
            raise BinanceClientError(f"Network error: {e}") from e

        except Exception as e:
            logger.error(f"Unexpected error while placing order: {e}")
            raise BinanceClientError(f"Unexpected error: {e}") from e

    def get_account_balance(self) -> list:
        """Convenience method, useful for sanity-checking credentials."""
        try:
            logger.info("REQUEST -> futures_account_balance")
            balance = self.client.futures_account_balance()
            logger.info(f"RESPONSE <- futures_account_balance: {balance}")
            return balance
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(f"Failed to fetch balance: {e}")
            raise BinanceClientError(f"Binance API error: {e}") from e
        except RequestException as e:
            logger.error(f"Network error while fetching balance: {e}")
            raise BinanceClientError(f"Network error: {e}") from e
