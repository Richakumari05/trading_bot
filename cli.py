#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot — CLI Entry Point
======================================================

Usage examples:
  python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  python cli.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3000
  python cli.py place --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 85000
  python cli.py account
  python cli.py orders --symbol BTCUSDT
  python cli.py interactive
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from typing import Optional

# ---------------------------------------------------------------------------
# Bootstrap: logging must be set up before importing bot modules that use it
# ---------------------------------------------------------------------------
from bot.logging_config import setup_logging

logger = setup_logging()  # initialises root "trading_bot" logger

from bot.client import BinanceClient, BinanceAPIError
from bot.orders import place_market_order, place_limit_order, place_stop_market_order


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

BANNER = r"""
╔══════════════════════════════════════════════════════╗
║       Binance Futures Testnet Trading Bot            ║
║       USDT-M Perpetuals  |  REST API v1              ║
╚══════════════════════════════════════════════════════╝
"""

def get_client() -> BinanceClient:
    """
    Build Binance client.
    """

    return BinanceClient()
    


def handle_errors(fn):
    """Decorator: catch expected exceptions and print friendly messages."""
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ValueError as e:
            print(f"\n❌  Validation error: {e}\n")
            logger.error("Validation error: %s", e)
            sys.exit(2)
        except BinanceAPIError as e:
            print(f"\n❌  Binance API error [{e.code}]: {e.msg}\n")
            logger.error("BinanceAPIError code=%s msg=%s", e.code, e.msg)
            sys.exit(3)
        except ConnectionError as e:
            print(f"\n❌  Network error: {e}\nCheck your internet connection and try again.\n")
            logger.error("Network error: %s", e)
            sys.exit(4)
        except Exception as e:
            print(f"\n❌  Unexpected error: {e}\n")
            logger.exception("Unexpected error: %s", e)
            sys.exit(99)
    return wrapper


# ---------------------------------------------------------------------------
# Sub-command handlers
# ---------------------------------------------------------------------------

@handle_errors
def cmd_place(args: argparse.Namespace):
    """Handle the 'place' sub-command."""
    order_type = args.type.upper()

    with get_client() as client:
        if order_type == "MARKET":
            place_market_order(
                client=client,
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
            )

        elif order_type == "LIMIT":
            if args.price is None:
                print("\n❌  --price is required for LIMIT orders.\n")
                sys.exit(2)
            place_limit_order(
                client=client,
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                price=args.price,
                time_in_force=args.tif,
            )

        elif order_type == "STOP_MARKET":
            if args.stop_price is None:
                print("\n❌  --stop-price is required for STOP_MARKET orders.\n")
                sys.exit(2)
            place_stop_market_order(
                client=client,
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                stop_price=args.stop_price,
            )

        else:
            print(f"\n❌  Unknown order type: {order_type}\n")
            sys.exit(2)


@handle_errors
def cmd_account(args: argparse.Namespace):
    """Handle the 'account' sub-command."""
    with get_client() as client:
        data = client.get_account()
        total_balance = data.get("totalWalletBalance", "N/A")
        avail_balance = data.get("availableBalance", "N/A")
        unrealised_pnl = data.get("totalUnrealizedProfit", "N/A")

        print(
            f"\n{'─'*41}\n"
            f"  ACCOUNT SUMMARY (Testnet)\n"
            f"{'─'*41}\n"
            f"  Total Wallet Balance : {total_balance} USDT\n"
            f"  Available Balance    : {avail_balance} USDT\n"
            f"  Unrealised PnL       : {unrealised_pnl} USDT\n"
            f"{'─'*41}\n"
        )
        logger.info(
            "Account fetched — balance=%s available=%s pnl=%s",
            total_balance, avail_balance, unrealised_pnl,
        )


@handle_errors
def cmd_orders(args: argparse.Namespace):
    """Handle the 'orders' sub-command (list open orders)."""
    with get_client() as client:
        symbol: Optional[str] = args.symbol.strip().upper() if args.symbol else None
        open_orders = client.get_open_orders(symbol=symbol)

        if not open_orders:
            print(f"\n  No open orders{' for ' + symbol if symbol else ''}.\n")
            return

        print(f"\n  Open orders ({len(open_orders)}):\n  {'─'*60}")
        for o in open_orders:
            print(
                f"  [{o.get('orderId')}] {o.get('symbol')} | "
                f"{o.get('side')} {o.get('type')} | "
                f"qty={o.get('origQty')} price={o.get('price')} | "
                f"status={o.get('status')}"
            )
        print(f"  {'─'*60}\n")
        logger.info("Listed %d open orders", len(open_orders))


def cmd_interactive(_args: argparse.Namespace):
    """
    Bonus: Enhanced interactive CLI with guided prompts.
    Walks the user through all required fields step by step.
    """
    print(BANNER)
    print("  Interactive Mode — follow the prompts.\n")

    def prompt(msg: str, default: str = "") -> str:
        suffix = f" [{default}]" if default else ""
        val = input(f"  {msg}{suffix}: ").strip()
        return val if val else default

    symbol = prompt("Symbol (e.g. BTCUSDT)").upper()
    if not symbol:
        print("Symbol is required.\n"); sys.exit(2)

    side = prompt("Side (BUY/SELL)").upper()
    order_type = prompt("Order type (MARKET / LIMIT / STOP_MARKET)").upper()
    quantity = prompt("Quantity")

    price = None
    stop_price = None

    if order_type == "LIMIT":
        price = prompt("Limit price")
    elif order_type == "STOP_MARKET":
        stop_price = prompt("Stop trigger price")

    # Confirm
    print(
        f"\n  ── Confirm ─────────────────────────────\n"
        f"  Symbol     : {symbol}\n"
        f"  Side       : {side}\n"
        f"  Type       : {order_type}\n"
        f"  Quantity   : {quantity}\n"
    )
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")

    confirm = prompt("\n  Send this order? (yes/no)", default="no").lower()
    if confirm not in ("yes", "y"):
        print("\n  Order cancelled.\n")
        return

    @handle_errors
    def _send():
        with get_client() as client:
            if order_type == "MARKET":
                place_market_order(client, symbol, side, quantity)
            elif order_type == "LIMIT":
                place_limit_order(client, symbol, side, quantity, price)
            elif order_type == "STOP_MARKET":
                place_stop_market_order(client, symbol, side, quantity, stop_price)
            else:
                print(f"\n❌  Unknown order type: {order_type}\n")
                sys.exit(2)

    _send()


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01\n"
            "  python cli.py place --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3000\n"
            "  python cli.py place --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 85000\n"
            "  python cli.py account\n"
            "  python cli.py orders --symbol BTCUSDT\n"
            "  python cli.py interactive\n"
        ),
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # --- place ---
    place = sub.add_parser("place", help="Place a new order")
    place.add_argument("--symbol",     required=True,  help="Trading pair e.g. BTCUSDT")
    place.add_argument("--side",       required=True,  choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    place.add_argument("--type",       required=True,  dest="type",
                       choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"],
                       help="Order type")
    place.add_argument("--quantity",   required=True,  help="Order quantity")
    place.add_argument("--price",      default=None,   help="Limit price (required for LIMIT)")
    place.add_argument("--stop-price", default=None,   dest="stop_price", help="Stop trigger price (for STOP_MARKET)")
    place.add_argument("--tif",        default="GTC",  choices=["GTC", "IOC", "FOK"], help="Time-in-force for LIMIT (default: GTC)")
    place.set_defaults(func=cmd_place)

    # --- account ---
    acc = sub.add_parser("account", help="Show account balances")
    acc.set_defaults(func=cmd_account)

    # --- orders ---
    ord_parser = sub.add_parser("orders", help="List open orders")
    ord_parser.add_argument("--symbol", default=None, help="Filter by symbol")
    ord_parser.set_defaults(func=cmd_orders)

    # --- interactive ---
    inter = sub.add_parser("interactive", help="Interactive guided order placement (bonus UX)")
    inter.set_defaults(func=cmd_interactive)

    return parser


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print(BANNER)
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
