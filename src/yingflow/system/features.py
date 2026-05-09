from __future__ import annotations

import math
from typing import List, Optional, Sequence, Tuple

from .types import Candle


def true_range(prev_close: float, high: float, low: float) -> float:
    return max(high - low, abs(high - prev_close), abs(low - prev_close))


def atr(candles: Sequence[Candle], lookback: int) -> Optional[float]:
    lb = int(lookback)
    if lb <= 0 or len(candles) < lb + 1:
        return None
    trs: List[float] = []
    # use last lb candles, requiring prev close for each
    for i in range(len(candles) - lb, len(candles)):
        prev = candles[i - 1].c
        cur = candles[i]
        trs.append(true_range(prev, cur.h, cur.l))
    return sum(trs) / len(trs) if trs else None


def range_bps_over_lookback(candles: Sequence[Candle], lookback: int) -> Optional[float]:
    lb = int(lookback)
    if lb <= 1 or len(candles) < lb:
        return None
    win = candles[-lb:]
    hi = max(c.h for c in win)
    lo = min(c.l for c in win)
    mid = (hi + lo) / 2.0
    if mid <= 0:
        return None
    return (hi - lo) / mid * 10_000.0


def breakout_levels(candles: Sequence[Candle], lookback: int) -> Optional[Tuple[float, float]]:
    lb = int(lookback)
    if lb <= 1 or len(candles) < lb:
        return None
    win = candles[-lb:]
    hi = max(c.h for c in win)
    lo = min(c.l for c in win)
    return hi, lo


def bps_to_frac(bps: float) -> float:
    return bps / 10_000.0


def frac_to_bps(frac: float) -> float:
    return frac * 10_000.0


def close_return_bps(prev_close: float, close: float) -> float:
    if prev_close <= 0 or close <= 0:
        return 0.0
    return math.log(close / prev_close) * 10_000.0


def kaufman_er(closes: Sequence[float]) -> Optional[float]:
    """
    Efficiency Ratio in [0,1]:
      abs(net change) / sum(abs changes)
    """
    if len(closes) < 2:
        return None
    net = abs(float(closes[-1] - closes[0]))
    denom = float(sum(abs(closes[i] - closes[i - 1]) for i in range(1, len(closes))))
    return (net / denom) if denom > 0 else 0.0


def drift_bps(closes: Sequence[float]) -> Optional[float]:
    if len(closes) < 2:
        return None
    a = float(closes[0])
    b = float(closes[-1])
    if a <= 0 or b <= 0:
        return None
    return math.log(b / a) * 10_000.0
