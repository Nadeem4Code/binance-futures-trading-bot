"""
Order placement logic.

Builds the correct parameter set for each order type and delegates the
actual API call to BinanceFuturesClient. Keeping this separate from the
client means adding a new order type never requires touching the API
wrapper itself.
"""
import logging

from bot.client import BinanceFuturesClient

logger = logging.getLogger("trading_bot")


class OrderManager:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }
        logger.info(f"Placing MARKET order: {params}")
        return self.client.place_order(**params)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC",
    ) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": time_in_force,
        }
        logger.info(f"Placing LIMIT order: {params}")
        return self.client.place_order(**params)

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = "GTC",
    ) -> dict:
        """Bonus order type: STOP (stop-limit).

        The order triggers a LIMIT order at `price` once the market
        reaches `stop_price`.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "timeInForce": time_in_force,
        }
        logger.info(f"Placing STOP-LIMIT order: {params}")
        return self.client.place_order(**params)
