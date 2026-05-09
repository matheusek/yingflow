from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Tuple


@dataclass(frozen=True)
class Trade:
    ts_ms: int
    price: float
    size: float  # base units
    side: str  # "Buy" or "Sell" (taker side)
    exec_id: Optional[str] = None
    seq: Optional[int] = None

    @property
    def sign(self) -> int:
        # Taker Buy means aggressive buy, positive.
        return 1 if self.side.lower() == "buy" else -1

    @property
    def notional(self) -> float:
        return self.price * self.size


def trade_imbalance(trades: Iterable[Trade]) -> Tuple[float, float, float]:
    """
    Returns (imbalance, buy_notional, sell_notional).
    imbalance in [-1,1] computed on notional:
      (buy - sell) / (buy + sell)
    """
    buy = 0.0
    sell = 0.0
    for t in trades:
        if t.sign > 0:
            buy += t.notional
        else:
            sell += t.notional
    denom = buy + sell
    if denom <= 0:
        return 0.0, buy, sell
    return (buy - sell) / denom, buy, sell


def parse_bybit_recent_trades(payload: dict) -> list[Trade]:
    out: list[Trade] = []
    for it in payload["result"]["list"]:
        out.append(
            Trade(
                ts_ms=int(it["time"]),
                price=float(it["price"]),
                size=float(it["size"]),
                side=str(it["side"]),
                exec_id=it.get("execId"),
                seq=int(it["seq"]) if "seq" in it and it["seq"] is not None else None,
            )
        )
    # Bybit returns newest-first.
    out.sort(key=lambda t: (t.ts_ms, t.exec_id or ""))
    return out

