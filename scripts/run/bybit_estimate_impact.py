#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from typing import List, Tuple

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.exchanges.bybit_public import BybitPublicClient  # noqa: E402


@dataclass(frozen=True)
class ImpactResult:
    side: str
    notional_usd: float
    qty: float
    mid: float
    vwap: float
    slippage_bps: float
    levels_used: int


def _consume_levels(levels: List[List[str]], qty: float) -> Tuple[float, int]:
    """
    levels: [[price, size], ...] as strings
    qty: base qty to consume
    Returns (vwap_price, levels_used)
    """
    remaining = qty
    notional = 0.0
    filled = 0.0
    used = 0
    for price_s, size_s in levels:
        p = float(price_s)
        sz = float(size_s)
        take = min(remaining, sz)
        if take <= 0:
            continue
        notional += take * p
        filled += take
        remaining -= take
        used += 1
        if remaining <= 1e-12:
            break
    if filled <= 0:
        raise RuntimeError("Could not fill any quantity from orderbook levels.")
    if remaining > 1e-9:
        raise RuntimeError("Not enough depth in provided orderbook to fill requested qty.")
    return notional / filled, used


def estimate_impact_from_orderbook(
    *,
    bids: List[List[str]],
    asks: List[List[str]],
    side: str,
    notional_usd: float,
) -> ImpactResult:
    best_bid = float(bids[0][0])
    best_ask = float(asks[0][0])
    mid = (best_bid + best_ask) / 2.0
    qty = notional_usd / mid

    if side == "buy":
        vwap, used = _consume_levels(asks, qty)
        slip_bps = (vwap - mid) / mid * 10_000.0
    elif side == "sell":
        vwap, used = _consume_levels(bids, qty)
        slip_bps = (mid - vwap) / mid * 10_000.0
    else:
        raise ValueError("side must be 'buy' or 'sell'")

    return ImpactResult(
        side=side,
        notional_usd=notional_usd,
        qty=qty,
        mid=mid,
        vwap=vwap,
        slippage_bps=slip_bps,
        levels_used=used,
    )


def main() -> int:
    p = argparse.ArgumentParser(description="Estimate market impact/slippage bps from Bybit orderbook.")
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--category", default="linear", choices=["linear", "spot", "inverse", "option"])
    p.add_argument("--notional", type=float, default=2000.0)
    p.add_argument("--limit", type=int, default=200)
    p.add_argument("--base-url", default="https://api.bybit.com")
    args = p.parse_args()

    client = BybitPublicClient(base_url=args.base_url)
    ob = client.get_orderbook(symbol=args.symbol, category=args.category, limit=args.limit)
    bids = ob["result"]["b"]
    asks = ob["result"]["a"]

    buy = estimate_impact_from_orderbook(bids=bids, asks=asks, side="buy", notional_usd=args.notional)
    sell = estimate_impact_from_orderbook(bids=bids, asks=asks, side="sell", notional_usd=args.notional)

    print(
        f"{args.symbol} notional={args.notional:.2f} mid={buy.mid:.6f} qty~{buy.qty:.6f} (base)"
    )
    print(f"buy_vwap={buy.vwap:.6f} slippage_bps={buy.slippage_bps:.4f} levels={buy.levels_used}")
    print(f"sell_vwap={sell.vwap:.6f} slippage_bps={sell.slippage_bps:.4f} levels={sell.levels_used}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
