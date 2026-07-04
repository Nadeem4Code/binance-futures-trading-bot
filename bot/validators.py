"""
Input validation utilities for CLI arguments.

Keeping validation separate from the CLI and API layers makes it easy to
unit test and reuse (e.g. from a future web UI).
"""

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}


class ValidationError(Exception):
    """Raised when user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.isalnum():
        raise ValidationError(f"Invalid symbol: '{symbol}'. Must be alphanumeric, e.g. BTCUSDT")
    return symbol.upper()


def validate_side(side: str) -> str:
    side = (side or "").upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side: '{side}'. Must be one of {sorted(VALID_SIDES)}")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = (order_type or "").upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type: '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}")
    return order_type


def validate_quantity(quantity) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid quantity: '{quantity}'. Must be a positive number")
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0")
    return quantity


def validate_price(price, order_type: str):
    """Price is required for LIMIT and STOP orders, ignored otherwise."""
    if order_type in ("LIMIT", "STOP"):
        if price is None:
            raise ValidationError(f"--price is required for {order_type} orders")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid price: '{price}'. Must be a positive number")
        if price <= 0:
            raise ValidationError("Price must be greater than 0")
        return price
    return None


def validate_stop_price(stop_price, order_type: str):
    """Stop price is required only for STOP (stop-limit) orders."""
    if order_type == "STOP":
        if stop_price is None:
            raise ValidationError("--stop-price is required for STOP orders")
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid stop price: '{stop_price}'. Must be a positive number")
        if stop_price <= 0:
            raise ValidationError("Stop price must be greater than 0")
        return stop_price
    return None
