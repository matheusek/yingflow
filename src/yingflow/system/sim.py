from __future__ import annotations

import csv
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Sequence, Tuple

from yingflow.costs import Side, SlippageModel, estimate_round_trip_costs

from .config import MVPConfig
from .features import atr, drift_bps, kaufman_er
from .metrics import Summary, monthly_pnl, summarize
from .signals import PendingBreakout, compression_breakout_retest_signal
from .types import Candle, Dir, Position, Trade


def _to_side(d: Dir) -> Side:
    return Side.LONG if d is Dir.LONG else Side.SHORT


def _notional_to_qty(notional_usd: float, price: float) -> float:
    return notional_usd / price if price > 0 else 0.0


def _pnl_usd(direction: Dir, qty_base: float, entry_price: float, exit_price: float) -> float:
    # For linear perp: PnL = qty * (exit - entry) for long; inverted for short.
    return qty_base * (exit_price - entry_price) * direction.sign


def _floor_dt(ts: datetime) -> datetime:
    # normalize to UTC date boundary
    return datetime(ts.year, ts.month, ts.day, tzinfo=timezone.utc)


def run_mvp_backtest(
    candles: Sequence[Candle],
    cfg: MVPConfig,
    *,
    slippage: Optional[SlippageModel] = None,
) -> Tuple[List[Trade], Summary, dict]:
    """
    Backtest the MVP strategy sequentially on candle closes, fills at next open.
    """
    if slippage is None:
        slippage = SlippageModel(bps_per_side=0.0, include_half_spread=True)

    trades: List[Trade] = []
    pos: Optional[Position] = None
    pending: Optional[PendingBreakout] = None

    # Daily counters to prevent overtrading.
    day = None
    trades_today = 0

    # Diagnostics counters
    signals = 0
    entries = 0
    filtered_er = 0
    filtered_drift = 0
    skipped_atr = 0

    bar_dt = candles[1].ts - candles[0].ts if len(candles) >= 2 else timedelta(minutes=5)

    for i in range(1, len(candles) - 1):
        cur = candles[i]
        nxt = candles[i + 1]

        d0 = _floor_dt(cur.ts)
        if day is None or d0 != day:
            day = d0
            trades_today = 0

        # 1) Manage open position on current bar using intrabar stop/tp, else time exit.
        if pos is not None:
            exit_price = None
            reason = None

            if pos.direction is Dir.LONG:
                if cur.l <= pos.stop_price:
                    exit_price = pos.stop_price
                    reason = "stop"
                elif cur.h >= pos.take_profit_price:
                    exit_price = pos.take_profit_price
                    reason = "tp"
            else:
                if cur.h >= pos.stop_price:
                    exit_price = pos.stop_price
                    reason = "stop"
                elif cur.l <= pos.take_profit_price:
                    exit_price = pos.take_profit_price
                    reason = "tp"

            if exit_price is None and cur.ts >= pos.max_exit_ts:
                exit_price = cur.c
                reason = "time"

            if exit_price is not None:
                pnl_gross = _pnl_usd(pos.direction, pos.qty_base, pos.entry_price, exit_price)
                # costs for round trip (taker both sides); funding omitted in MVP (intraday)
                costs = estimate_round_trip_costs(
                    side=_to_side(pos.direction),
                    entry_notional_usd=cfg.notional_usd,
                    exit_notional_usd=cfg.notional_usd,
                    entry_fee_rate=cfg.taker_fee_rate,
                    exit_fee_rate=cfg.taker_fee_rate,
                    entry_spread_bps=cfg.spread_bps,
                    exit_spread_bps=cfg.spread_bps,
                    slippage=slippage,
                    funding_events=(),
                )
                pnl_net = pnl_gross - costs.total_usd
                trades.append(
                    Trade(
                        direction=pos.direction,
                        entry_ts=pos.entry_ts,
                        exit_ts=cur.ts,
                        entry_price=pos.entry_price,
                        exit_price=exit_price,
                        qty_base=pos.qty_base,
                        pnl_usd_gross=pnl_gross,
                        costs_usd=costs.total_usd,
                        pnl_usd_net=pnl_net,
                        exit_reason=reason or "exit",
                    )
                )
                pos = None
                pending = None  # reset state after exit
                continue

        # 2) If flat, compute signal at close and enter at next open.
        if pos is None and trades_today < cfg.max_trades_per_day:
            entry_dir, pending = compression_breakout_retest_signal(
                candles=candles,
                i=i,
                lookback=cfg.lookback_bars,
                compress_range_bps_max=cfg.compress_range_bps_max,
                breakout_buffer_bps=cfg.breakout_buffer_bps,
                retest_tolerance_bps=cfg.retest_tolerance_bps,
                max_retest_wait_bars=cfg.max_retest_wait_bars,
                pending=pending,
            )
            if entry_dir is None:
                continue
            signals += 1

            # Regime filters: avoid chop and avoid fading the higher-timeframe drift.
            closes = [c.c for c in candles[: i + 1]]
            if len(closes) >= cfg.er_lookback_bars:
                er = kaufman_er(closes[-cfg.er_lookback_bars :])
                if er is None or er < cfg.er_min:
                    filtered_er += 1
                    continue

            if len(closes) >= cfg.drift_lookback_bars:
                d = drift_bps(closes[-cfg.drift_lookback_bars :])
                if d is None or abs(d) < cfg.drift_min_abs_bps:
                    filtered_drift += 1
                    continue
                # Align direction with drift sign.
                if (d > 0 and entry_dir is Dir.SHORT) or (d < 0 and entry_dir is Dir.LONG):
                    filtered_drift += 1
                    continue

            # Fill at next open as taker (conservative).
            entry_price = nxt.o
            qty = _notional_to_qty(cfg.notional_usd, entry_price)

            a = atr(candles[: i + 1], cfg.atr_lookback)
            if a is None or a <= 0:
                skipped_atr += 1
                continue

            # Stop distance in price units.
            stop_dist = cfg.stop_atr_mult * a
            if entry_dir is Dir.LONG:
                stop_price = entry_price - stop_dist
                tp_price = entry_price + cfg.take_profit_r * stop_dist
            else:
                stop_price = entry_price + stop_dist
                tp_price = entry_price - cfg.take_profit_r * stop_dist

            max_exit_ts = nxt.ts + (bar_dt * cfg.max_hold_bars)
            pos = Position(
                direction=entry_dir,
                entry_ts=nxt.ts,
                entry_price=entry_price,
                qty_base=qty,
                stop_price=stop_price,
                take_profit_price=tp_price,
                max_exit_ts=max_exit_ts,
            )
            trades_today += 1
            entries += 1

    summary = summarize(trades)
    month = monthly_pnl(trades)
    extras = {
        "monthly_pnl": month,
        "diagnostics": {
            "signals": signals,
            "entries": entries,
            "filtered_er": filtered_er,
            "filtered_drift": filtered_drift,
            "skipped_atr": skipped_atr,
        },
    }
    return trades, summary, extras


def write_trades_csv(trades: Sequence[Trade], path: str) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "direction",
                "entry_ts",
                "exit_ts",
                "entry_price",
                "exit_price",
                "qty_base",
                "pnl_usd_gross",
                "costs_usd",
                "pnl_usd_net",
                "exit_reason",
            ],
        )
        w.writeheader()
        for t in trades:
            w.writerow(
                {
                    "direction": t.direction.value,
                    "entry_ts": t.entry_ts.isoformat(),
                    "exit_ts": t.exit_ts.isoformat(),
                    "entry_price": f"{t.entry_price:.8f}",
                    "exit_price": f"{t.exit_price:.8f}",
                    "qty_base": f"{t.qty_base:.8f}",
                    "pnl_usd_gross": f"{t.pnl_usd_gross:.8f}",
                    "costs_usd": f"{t.costs_usd:.8f}",
                    "pnl_usd_net": f"{t.pnl_usd_net:.8f}",
                    "exit_reason": t.exit_reason,
                }
            )
