"""
Binance Futures Testnet REST client.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"

DEFAULT_TIMEOUT = 10
RECV_WINDOW = 5000


class BinanceAPIError(Exception):
    """Raised when Binance returns an error response."""

    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(f"Binance API error [{code}]: {msg}")


class BinanceClient:
    """
    Thin wrapper around Binance Futures Testnet REST API.
    """

    def __init__(
        self,
        base_url: str = TESTNET_BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
    ):

        # --------------------------------------------------
        # PASTE YOUR BINANCE TESTNET KEYS BELOW
        # --------------------------------------------------

        self.api_key = "eHp1qCcvt1NMSanDdLQQIxelHIONbY1dM7inVys7RHAWJucFuwJJDkLw8ajPEBxd"

        self._api_secret = (
            "MmXd571ecbYmpB2sI7SVZPckiGUTF9ZGP3qiEBc6ATgq0DZjBSKTer0ttyqV7fT8"
        ).encode()

        # --------------------------------------------------

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        self._session = requests.Session()

        self._session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )

        logger.info(
            "BinanceClient initialised. Base URL: %s",
            self.base_url
        )

    # ----------------------------------------------------------
    # Internal Helpers
    # ----------------------------------------------------------

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign(self, params: Dict[str, Any]) -> str:

        query_string = urlencode(params)

        signature = hmac.new(
            self._api_secret,
            query_string.encode(),
            hashlib.sha256,
        ).hexdigest()

        return signature

    def _signed_params(
        self,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        p = dict(params or {})

        p["timestamp"] = self._timestamp()
        p["recvWindow"] = RECV_WINDOW
        p["signature"] = self._sign(p)

        return p

    def _handle_response(
        self,
        response: requests.Response,
    ) -> Dict[str, Any]:

        try:
            data = response.json()

        except ValueError:
            response.raise_for_status()
            return {}

        if (
            isinstance(data, dict)
            and "code" in data
            and data["code"] < 0
        ):
            raise BinanceAPIError(
                data["code"],
                data.get("msg", "Unknown error"),
            )

        response.raise_for_status()

        return data

    # ----------------------------------------------------------
    # Public API Methods
    # ----------------------------------------------------------

    def get_server_time(self) -> int:

        url = f"{self.base_url}/fapi/v1/time"

        resp = self._session.get(
            url,
            timeout=self.timeout,
        )

        data = self._handle_response(resp)

        return data["serverTime"]

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
    ) -> Dict[str, Any]:

        url = f"{self.base_url}/fapi/v1/order"

        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        signed = self._signed_params(params)

        resp = self._session.post(
            url,
            data=signed,
            timeout=self.timeout,
        )

        return self._handle_response(resp)

    def get_account(self) -> Dict[str, Any]:

        url = f"{self.base_url}/fapi/v2/account"

        params = self._signed_params()

        resp = self._session.get(
            url,
            params=params,
            timeout=self.timeout,
        )

        return self._handle_response(resp)

    def close(self):

        self._session.close()

    def __enter__(self):

        return self

    def __exit__(self, *_):

        self.close()