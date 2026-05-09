from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from yingflow.system.features import atr
from yingflow.system.types import Candle


@dataclass(frozen=True)
class SmartMoneyState:
    last_swing_high: float | None = None
    last_swing_low: float | None = None
    last_break_direction: int = 0  # 1 up, -1 down, 0 none


@dataclass(frozen=True)
class SwingPoint:
    index: int
    price: float
    kind: str  # "high" or "low"


def confirmed_swing_points(
    candles: Sequence[Candle],
    *,
    left: int = 2,
    right: int = 2,
) -> list[SwingPoint]:
    swings: list[SwingPoint] = []
    if left <= 0 or right <= 0:
        return swings
    for i in range(left, len(candles) - right):
        cur = candles[i]
        prev = candles[i - left : i]
        nxt = candles[i + 1 : i + 1 + right]
        if all(cur.h > c.h for c in prev) and all(cur.h >= c.h for c in nxt):
            swings.append(SwingPoint(index=i, price=cur.h, kind="high"))
        if all(cur.l < c.l for c in prev) and all(cur.l <= c.l for c in nxt):
            swings.append(SwingPoint(index=i, price=cur.l, kind="low"))
    return swings


def liquidity_sweep_features(
    candles: Sequence[Candle],
    *,
    i: int,
    lookback: int = 20,
    min_sweep_bps: float = 1.0,
) -> dict[str, float]:
    if i < lookback or i >= len(candles):
        return _zero_sweep()
    cur = candles[i]
    hist = candles[i - lookback : i]
    prev_high = max(c.h for c in hist)
    prev_low = min(c.l for c in hist)
    high_breach_bps = _breach_bps(prev_high, cur.h, side="up")
    low_breach_bps = _breach_bps(prev_low, cur.l, side="down")

    bearish_sweep = 1.0 if high_breach_bps >= min_sweep_bps and cur.c < prev_high else 0.0
    bullish_sweep = 1.0 if low_breach_bps >= min_sweep_bps and cur.c > prev_low else 0.0
    return {
        "prev_swing_high": prev_high,
        "prev_swing_low": prev_low,
        "high_breach_bps": high_breach_bps,
        "low_breach_bps": low_breach_bps,
        "bearish_sweep": bearish_sweep,
        "bullish_sweep": bullish_sweep,
    }


def displacement_features(
    candles: Sequence[Candle],
    *,
    i: int,
    atr_lookback: int = 14,
) -> dict[str, float]:
    if i <= 0 or i >= len(candles):
        return {
            "bar_range": 0.0,
            "bar_body": 0.0,
            "bar_range_atr": 0.0,
            "bar_body_atr": 0.0,
            "close_location": 0.5,
            "displacement_up": 0.0,
            "displacement_down": 0.0,
        }
    cur = candles[i]
    a = atr(candles[: i + 1], atr_lookback)
    bar_range = cur.h - cur.l
    bar_body = abs(cur.c - cur.o)
    close_location = ((cur.c - cur.l) / bar_range) if bar_range > 0 else 0.5
    range_atr = (bar_range / a) if a and a > 0 else 0.0
    body_atr = (bar_body / a) if a and a > 0 else 0.0
    displacement_up = 1.0 if cur.c > cur.o and range_atr >= 1.5 and body_atr >= 0.8 else 0.0
    displacement_down = 1.0 if cur.c < cur.o and range_atr >= 1.5 and body_atr >= 0.8 else 0.0
    return {
        "bar_range": bar_range,
        "bar_body": bar_body,
        "bar_range_atr": range_atr,
        "bar_body_atr": body_atr,
        "close_location": close_location,
        "displacement_up": displacement_up,
        "displacement_down": displacement_down,
    }


def fair_value_gap_features(
    candles: Sequence[Candle],
    *,
    i: int,
    min_gap_bps: float = 1.0,
) -> dict[str, float]:
    if i < 2 or i >= len(candles):
        return {
            "bullish_fvg": 0.0,
            "bearish_fvg": 0.0,
            "bullish_fvg_bps": 0.0,
            "bearish_fvg_bps": 0.0,
        }
    left = candles[i - 2]
    cur = candles[i]
    bullish_gap = max(0.0, cur.l - left.h)
    bearish_gap = max(0.0, left.l - cur.h)
    bullish_bps = (bullish_gap / left.h * 10_000.0) if left.h > 0 else 0.0
    bearish_bps = (bearish_gap / left.l * 10_000.0) if left.l > 0 else 0.0
    return {
        "bullish_fvg": 1.0 if bullish_bps >= min_gap_bps else 0.0,
        "bearish_fvg": 1.0 if bearish_bps >= min_gap_bps else 0.0,
        "bullish_fvg_bps": bullish_bps,
        "bearish_fvg_bps": bearish_bps,
    }


def bos_choch_features(
    candles: Sequence[Candle],
    *,
    i: int,
    state: SmartMoneyState,
    swing_left: int = 2,
    swing_right: int = 2,
) -> tuple[dict[str, float], SmartMoneyState]:
    if i >= len(candles):
        return _zero_bos_choch(), state
    cur = candles[i]
    swings = confirmed_swing_points(candles[: i + 1], left=swing_left, right=swing_right)

    last_high = state.last_swing_high
    last_low = state.last_swing_low
    for swing in swings[-4:]:
        if swing.kind == "high":
            last_high = swing.price
        elif swing.kind == "low":
            last_low = swing.price

    bos_up = 1.0 if last_high is not None and cur.c > last_high else 0.0
    bos_down = 1.0 if last_low is not None and cur.c < last_low else 0.0
    choch_up = 1.0 if bos_up and state.last_break_direction < 0 else 0.0
    choch_down = 1.0 if bos_down and state.last_break_direction > 0 else 0.0

    new_direction = state.last_break_direction
    if bos_up:
        new_direction = 1
    elif bos_down:
        new_direction = -1

    new_state = SmartMoneyState(
        last_swing_high=last_high,
        last_swing_low=last_low,
        last_break_direction=new_direction,
    )
    return {
        "bos_up": bos_up,
        "bos_down": bos_down,
        "choch_up": choch_up,
        "choch_down": choch_down,
        "tracked_swing_high": last_high or 0.0,
        "tracked_swing_low": last_low or 0.0,
    }, new_state


def smart_money_summary(candles: Sequence[Candle]) -> dict[str, float]:
    state = SmartMoneyState()
    swings = confirmed_swing_points(candles)
    swings_by_index: dict[int, list[SwingPoint]] = {}
    for swing in swings:
        swings_by_index.setdefault(swing.index, []).append(swing)
    bullish_sweeps = 0
    bearish_sweeps = 0
    bullish_fvg = 0
    bearish_fvg = 0
    displacement_up = 0
    displacement_down = 0
    bos_up = 0
    bos_down = 0
    choch_up = 0
    choch_down = 0
    for i in range(len(candles)):
        for swing in swings_by_index.get(i, ()):
            if swing.kind == "high":
                state = SmartMoneyState(
                    last_swing_high=swing.price,
                    last_swing_low=state.last_swing_low,
                    last_break_direction=state.last_break_direction,
                )
            else:
                state = SmartMoneyState(
                    last_swing_high=state.last_swing_high,
                    last_swing_low=swing.price,
                    last_break_direction=state.last_break_direction,
                )
        sweep = liquidity_sweep_features(candles, i=i)
        disp = displacement_features(candles, i=i)
        fvg = fair_value_gap_features(candles, i=i)
        bos = _structure_break_features(candles[i], state)
        if bos["bos_up"]:
            state = SmartMoneyState(
                last_swing_high=state.last_swing_high,
                last_swing_low=state.last_swing_low,
                last_break_direction=1,
            )
        elif bos["bos_down"]:
            state = SmartMoneyState(
                last_swing_high=state.last_swing_high,
                last_swing_low=state.last_swing_low,
                last_break_direction=-1,
            )
        bullish_sweeps += int(sweep["bullish_sweep"])
        bearish_sweeps += int(sweep["bearish_sweep"])
        bullish_fvg += int(fvg["bullish_fvg"])
        bearish_fvg += int(fvg["bearish_fvg"])
        displacement_up += int(disp["displacement_up"])
        displacement_down += int(disp["displacement_down"])
        bos_up += int(bos["bos_up"])
        bos_down += int(bos["bos_down"])
        choch_up += int(bos["choch_up"])
        choch_down += int(bos["choch_down"])
    return {
        "swing_points": float(len(swings)),
        "bullish_sweeps": float(bullish_sweeps),
        "bearish_sweeps": float(bearish_sweeps),
        "bullish_fvg": float(bullish_fvg),
        "bearish_fvg": float(bearish_fvg),
        "displacement_up": float(displacement_up),
        "displacement_down": float(displacement_down),
        "bos_up": float(bos_up),
        "bos_down": float(bos_down),
        "choch_up": float(choch_up),
        "choch_down": float(choch_down),
    }


def _breach_bps(level: float, price: float, *, side: str) -> float:
    if level <= 0:
        return 0.0
    if side == "up":
        return max(0.0, (price - level) / level * 10_000.0)
    return max(0.0, (level - price) / level * 10_000.0)


def _zero_sweep() -> dict[str, float]:
    return {
        "prev_swing_high": 0.0,
        "prev_swing_low": 0.0,
        "high_breach_bps": 0.0,
        "low_breach_bps": 0.0,
        "bearish_sweep": 0.0,
        "bullish_sweep": 0.0,
    }


def _zero_bos_choch() -> dict[str, float]:
    return {
        "bos_up": 0.0,
        "bos_down": 0.0,
        "choch_up": 0.0,
        "choch_down": 0.0,
        "tracked_swing_high": 0.0,
        "tracked_swing_low": 0.0,
    }


def _structure_break_features(cur: Candle, state: SmartMoneyState) -> dict[str, float]:
    last_high = state.last_swing_high
    last_low = state.last_swing_low
    bos_up = 1.0 if last_high is not None and cur.c > last_high else 0.0
    bos_down = 1.0 if last_low is not None and cur.c < last_low else 0.0
    choch_up = 1.0 if bos_up and state.last_break_direction < 0 else 0.0
    choch_down = 1.0 if bos_down and state.last_break_direction > 0 else 0.0
    return {
        "bos_up": bos_up,
        "bos_down": bos_down,
        "choch_up": choch_up,
        "choch_down": choch_down,
        "tracked_swing_high": last_high or 0.0,
        "tracked_swing_low": last_low or 0.0,
    }
