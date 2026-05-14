"""
Order placement logic.

Sits between the CLI layer and the raw BinanceClient.
Formats responses into human-readable summaries.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.validators import validate_all

logger = logging.getLogger("trading_bot.orders")


# ---------------------------------------------------------------------------
# Formatters
# ---------------------------------------------------------------------------

def format_order_request(params: Dict[str, Any]) -> str:
    """Return a pretty string summarising what we're about to send."""
    lines = [
        "┌─────────────────────────────────────┐",
        "│         ORDER REQUEST SUMMARY        │",
        "├─────────────────────────────────────┤",
        f"│  Symbol     : {params['symbol']:<22} │",
        f"│  Side       : {params['side']:<22} │",
        f"│  Type       : {params['order_type']:<22} │",
        f"│  Quantity   : {params['quantity']:<22} │",
    ]
    if "price" in params:
        lines.append(f"│  Price      : {params['price']:<22} │")
    lines.append("└─────────────────────────────────────┘")
    return "\n".join(lines)


def format_order_response(resp: Dict[str, Any]) -> str:
    """Return a pretty string summarising the Binance response."""
    order_id = resp.get("orderId", "N/A")
    status = resp.get("status", "N/A")
    exec_qty = resp.get("executedQty", "0")
    avg_price = resp.get("avgPrice", resp.get("price", "N/A"))
    client_id = resp.get("clientOrderId", "N/A")
    symbol = resp.get("symbol", "N/A")
    side = resp.get("side", "N/A")
    order_type = resp.get("type", "N/A")
    time_in_force = resp.get("timeInForce", "N/A")

    lines = [
        "┌─────────────────────────────────────┐",
        "│         ORDER RESPONSE DETAILS       │",
        "├─────────────────────────────────────┤",
        f"│  Order ID   : {str(order_id):<22} │",
        f"│  Client ID  : {str(client_id)[:22]:<22} │",
        f"│  Symbol     : {symbol:<22} │",
        f"│  Side       : {side:<22} │",
        f"│  Type       : {order_type:<22} │",
        f"│  Status     : {status:<22} │",
        f"│  Exec Qty   : {exec_qty:<22} │",
        f"│  Avg Price  : {str(avg_price):<22} │",
        f"│  TIF        : {time_in_force:<22} │",
        "└─────────────────────────────────────┘",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Core order functions
# ---------------------------------------------------------------------------

def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: str | float,
) -> Dict[str, Any]:
    """
    Validate inputs and place a MARKET order.

    Returns:
        Binance order response dict.
    Raises:
        ValueError: On invalid inputs.
        BinanceAPIError: On API-level failures.
    """
    params = validate_all(symbol, side, "MARKET", quantity)
    logger.info("Placing MARKET order: %s", params)
    print(format_order_request(params))

    resp = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="MARKET",
        quantity=params["quantity"],
    )

    print(format_order_response(resp))
    print("\n✅  MARKET order placed successfully!\n")
    return resp


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: str | float,
    price: str | float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Validate inputs and place a LIMIT order.

    Returns:
        Binance order response dict.
    Raises:
        ValueError: On invalid inputs.
        BinanceAPIError: On API-level failures.
    """
    params = validate_all(symbol, side, "LIMIT", quantity, price)
    logger.info("Placing LIMIT order: %s", params)
    print(format_order_request(params))

    resp = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="LIMIT",
        quantity=params["quantity"],
        price=params["price"],
        time_in_force=time_in_force,
    )

    print(format_order_response(resp))
    print("\n✅  LIMIT order placed successfully!\n")
    return resp


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: str | float,
    stop_price: str | float,
) -> Dict[str, Any]:
    """
    Validate inputs and place a STOP_MARKET order (bonus order type).

    Returns:
        Binance order response dict.
    Raises:
        ValueError: On invalid inputs.
        BinanceAPIError: On API-level failures.
    """
    # Validate stop_price using LIMIT validator (same rules)
    params = validate_all(symbol, side, "STOP_MARKET", quantity, stop_price)
    # Rename 'price' key to 'stop_price' for display clarity
    display_params = {**params, "stop_price": params.pop("price", None)}
    logger.info("Placing STOP_MARKET order: %s", display_params)

    # Build summary manually since it has stop_price instead of price
    print(
        f"\n{'─'*41}\n"
        f"  ORDER REQUEST SUMMARY\n"
        f"  Symbol     : {params['symbol']}\n"
        f"  Side       : {params['side']}\n"
        f"  Type       : STOP_MARKET\n"
        f"  Quantity   : {params['quantity']}\n"
        f"  Stop Price : {display_params.get('stop_price', 'N/A')}\n"
        f"{'─'*41}\n"
    )

    resp = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="STOP_MARKET",
        quantity=params["quantity"],
        stop_price=display_params.get("stop_price"),
    )

    print(format_order_response(resp))
    print("\n✅  STOP_MARKET order placed successfully!\n")
    return resp
