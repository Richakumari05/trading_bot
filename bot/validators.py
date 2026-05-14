"""
Input validation for trading bot CLI parameters.
All validators raise ValueError with clear messages on failure.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Optional

VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}
VALID_SIDES = {"BUY", "SELL"}

# Binance Futures minimum notional is usually $5; we enforce a soft floor here.
MIN_QUANTITY = Decimal("0.000001")
MIN_PRICE = Decimal("0.000001")


def validate_symbol(symbol: str) -> str:
    """Return uppercased symbol or raise ValueError."""
    symbol = symbol.strip().upper()
    if not symbol or not symbol.isalnum():
        raise ValueError(
            f"Invalid symbol '{symbol}'. Must be alphanumeric (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """Return uppercased side or raise ValueError."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """Return uppercased order type or raise ValueError."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str | float) -> str:
    """Return quantity as string (Binance expects strings) or raise ValueError."""
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValueError(f"Invalid quantity '{quantity}'. Must be a positive number.")

    if qty <= 0:
        raise ValueError(f"Quantity must be > 0, got {qty}.")
    if qty < MIN_QUANTITY:
        raise ValueError(f"Quantity {qty} is below minimum allowed ({MIN_QUANTITY}).")
    return str(qty)


def validate_price(price: str | float | None, order_type: str) -> Optional[str]:
    """
    Validate price based on order type.
    - MARKET: price must be None (ignored).
    - LIMIT / STOP_MARKET: price is required and must be > 0.
    Returns price as string or None.
    """
    order_type = order_type.strip().upper()

    if order_type == "MARKET":
        if price is not None:
            # Warn but don't fail — just ignore it
            return None
        return None

    # LIMIT or STOP_MARKET require a price
    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")

    try:
        p = Decimal(str(price))
    except InvalidOperation:
        raise ValueError(f"Invalid price '{price}'. Must be a positive number.")

    if p <= 0:
        raise ValueError(f"Price must be > 0, got {p}.")
    if p < MIN_PRICE:
        raise ValueError(f"Price {p} is below minimum allowed ({MIN_PRICE}).")

    return str(p)


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
) -> dict:
    """
    Run all validations and return a clean dict of validated parameters.
    Raises ValueError on the first validation failure.
    """
    v_symbol = validate_symbol(symbol)
    v_side = validate_side(side)
    v_type = validate_order_type(order_type)
    v_qty = validate_quantity(quantity)
    v_price = validate_price(price, v_type)

    result = {
        "symbol": v_symbol,
        "side": v_side,
        "order_type": v_type,
        "quantity": v_qty,
    }
    if v_price is not None:
        result["price"] = v_price
    return result
