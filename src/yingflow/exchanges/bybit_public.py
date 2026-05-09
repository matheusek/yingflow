from __future__ import annotations

import json
from dataclasses import dataclass
import ssl
from urllib.parse import urlencode
from urllib.request import urlopen
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class BybitPublicClient:
    """
    Thin wrapper over Bybit V5 public market endpoints.
    Docs: https://bybit-exchange.github.io/docs/v5/intro
    """

    base_url: str = "https://api.bybit.com"
    timeout_s: float = 20.0
    verify_ssl: bool = True

    def _get(self, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        qs = urlencode(params)
        url = f"{self.base_url}{path}?{qs}" if qs else f"{self.base_url}{path}"
        context = None
        if not self.verify_ssl:
            context = ssl._create_unverified_context()
        with urlopen(url, timeout=self.timeout_s, context=context) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if payload.get("retCode") != 0:
            raise RuntimeError(f"Bybit error retCode={payload.get('retCode')}: {payload}")
        return payload

    def get_kline(
        self,
        *,
        symbol: str,
        interval: str,
        category: str = "linear",
        start_ms: Optional[int] = None,
        end_ms: Optional[int] = None,
        limit: int = 200,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "interval": interval,
            "limit": limit,
        }
        if start_ms is not None:
            params["start"] = int(start_ms)
        if end_ms is not None:
            params["end"] = int(end_ms)
        return self._get("/v5/market/kline", params)

    def get_orderbook(
        self,
        *,
        symbol: str,
        category: str = "linear",
        limit: int = 25,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "limit": limit,
        }
        return self._get("/v5/market/orderbook", params)

    def get_funding_history(
        self,
        *,
        symbol: str,
        category: str = "linear",
        start_ms: Optional[int] = None,
        end_ms: Optional[int] = None,
        limit: int = 200,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "limit": limit,
        }
        if start_ms is not None:
            params["startTime"] = int(start_ms)
        if end_ms is not None:
            params["endTime"] = int(end_ms)
        return self._get("/v5/market/funding/history", params)

    def get_recent_trades(
        self,
        *,
        symbol: str,
        category: str = "linear",
        limit: int = 1000,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "limit": limit,
        }
        return self._get("/v5/market/recent-trade", params)

    def get_open_interest(
        self,
        *,
        symbol: str,
        interval_time: str = "5min",
        category: str = "linear",
        start_ms: Optional[int] = None,
        end_ms: Optional[int] = None,
        limit: int = 200,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "intervalTime": interval_time,
            "limit": limit,
        }
        if start_ms is not None:
            params["startTime"] = int(start_ms)
        if end_ms is not None:
            params["endTime"] = int(end_ms)
        return self._get("/v5/market/open-interest", params)
