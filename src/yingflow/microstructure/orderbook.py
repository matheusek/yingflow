from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class OrderBookSnapshot:
    """
    bids/asks levels as (price, qty) in base units.
    Levels sorted best-to-worse.
    """

    bids: Sequence[Tuple[float, float]]
    asks: Sequence[Tuple[float, float]]

    @property
    def best_bid(self) -> float:
        return float(self.bids[0][0])

    @property
    def best_ask(self) -> float:
        return float(self.asks[0][0])

    @property
    def mid(self) -> float:
        return (self.best_bid + self.best_ask) / 2.0


def spread_bps(ob: OrderBookSnapshot) -> float:
    mid = ob.mid
    if mid <= 0:
        return 0.0
    sp = max(0.0, ob.best_ask - ob.best_bid)
    return sp / mid * 10_000.0


def orderbook_imbalance(
    ob: OrderBookSnapshot,
    *,
    levels: int = 10,
) -> float:
    """
    Imbalance in [-1,1] based on top-N quantity:
      (sum_bid - sum_ask) / (sum_bid + sum_ask)
    """
    lv = max(1, int(levels))
    sb = sum(q for _, q in list(ob.bids)[:lv])
    sa = sum(q for _, q in list(ob.asks)[:lv])
    denom = sb + sa
    if denom <= 0:
        return 0.0
    return (sb - sa) / denom


def _consume(levels: Sequence[Tuple[float, float]], qty: float) -> Tuple[float, int]:
    remaining = qty
    notional = 0.0
    filled = 0.0
    used = 0
    for p, q in levels:
        take = min(remaining, q)
        if take <= 0:
            continue
        notional += take * p
        filled += take
        remaining -= take
        used += 1
        if remaining <= 1e-12:
            break
    if remaining > 1e-9:
        raise ValueError("Insufficient depth for requested qty.")
    vwap = notional / filled if filled > 0 else float("nan")
    return vwap, used


def estimate_impact_bps(
    ob: OrderBookSnapshot,
    *,
    side: str,
    notional_usd: float,
    mid_override: Optional[float] = None,
) -> Tuple[float, int]:
    """
    Estimate slippage bps vs mid using current orderbook levels.

    side: 'buy' (hits asks) or 'sell' (hits bids)
    Returns (slippage_bps, levels_used).
    """
    mid = float(mid_override) if mid_override is not None else ob.mid
    if mid <= 0:
        return 0.0, 0
    qty = notional_usd / mid

    if side == "buy":
        vwap, used = _consume(ob.asks, qty)
        slip = (vwap - mid) / mid * 10_000.0
        return slip, used
    if side == "sell":
        vwap, used = _consume(ob.bids, qty)
        slip = (mid - vwap) / mid * 10_000.0
        return slip, used
    raise ValueError("side must be 'buy' or 'sell'")


def parse_bybit_orderbook(payload: dict) -> OrderBookSnapshot:
    """
    Convert Bybit V5 orderbook payload to OrderBookSnapshot.
    """
    bids_raw = payload["result"]["b"]
    asks_raw = payload["result"]["a"]
    bids = [(float(p), float(q)) for p, q in bids_raw]
    asks = [(float(p), float(q)) for p, q in asks_raw]
    return OrderBookSnapshot(bids=bids, asks=asks)

