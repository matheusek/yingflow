from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence

from .features import bps_to_frac, breakout_levels, range_bps_over_lookback
from .types import Candle, Dir


@dataclass
class PendingBreakout:
    direction: Dir
    breakout_level: float  # range high for long, range low for short
    started_idx: int


def compression_breakout_retest_signal(
    candles: Sequence[Candle],
    *,
    i: int,
    lookback: int,
    compress_range_bps_max: float,
    breakout_buffer_bps: float,
    retest_tolerance_bps: float,
    max_retest_wait_bars: int,
    pending: Optional[PendingBreakout],
) -> tuple[Optional[Dir], Optional[PendingBreakout]]:
    """
    Sequential signal:
    - detect compression in lookback window
    - detect breakout close beyond range + buffer (creates pending)
    - enter on retest within tolerance within a max wait window

    Returns (entry_dir, pending_state).
    Entry happens at bar i close decision; simulator will fill at next bar open.
    """

    if i <= 0 or i >= len(candles):
        return None, pending

    # 1) Update / expire pending
    if pending is not None:
        if i - pending.started_idx > max_retest_wait_bars:
            pending = None

    # 2) If pending exists, check retest condition on current bar (no lookahead).
    cur = candles[i]
    if pending is not None:
        tol = bps_to_frac(retest_tolerance_bps)
        lvl = pending.breakout_level
        if pending.direction is Dir.LONG:
            # Retest: intrabar low touches near lvl, and close remains above lvl.
            if cur.l <= lvl * (1 + tol) and cur.c > lvl:
                return Dir.LONG, None
        else:
            if cur.h >= lvl * (1 - tol) and cur.c < lvl:
                return Dir.SHORT, None

    # 3) No pending: check compression + breakout.
    # IMPORTANT: define the range from *past* bars only (exclude current bar),
    # otherwise you leak the current bar's high/low into the breakout level and kill signals.
    if i < lookback:
        return None, pending

    hist = candles[:i]  # up to i-1

    rbps = range_bps_over_lookback(hist, lookback)
    if rbps is None or rbps > compress_range_bps_max:
        return None, pending

    levels = breakout_levels(hist, lookback)
    if levels is None:
        return None, pending
    hi, lo = levels

    buf = bps_to_frac(breakout_buffer_bps)
    if cur.c > hi * (1 + buf):
        return None, PendingBreakout(direction=Dir.LONG, breakout_level=hi, started_idx=i)
    if cur.c < lo * (1 - buf):
        return None, PendingBreakout(direction=Dir.SHORT, breakout_level=lo, started_idx=i)

    return None, pending
