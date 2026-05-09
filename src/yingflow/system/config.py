from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MVPConfig:
    symbol: str = "SOLUSDT"
    interval: str = "5m"

    # Trading & sizing
    notional_usd: float = 2000.0
    taker_fee_rate: float = 0.00055
    spread_bps: float = 1.17  # baseline; override with measured snapshots if desired

    # Strategy: compression -> breakout -> retest entry
    lookback_bars: int = 24  # 2h on 5m
    compress_range_bps_max: float = 120.0  # if range over lookback is below this, consider "compression"
    breakout_buffer_bps: float = 5.0  # require close beyond range by buffer
    retest_tolerance_bps: float = 10.0  # price can come back to within tol around breakout level
    max_retest_wait_bars: int = 6  # 30m

    # Exits (bracket)
    stop_atr_mult: float = 1.2
    take_profit_r: float = 2.0
    max_hold_bars: int = 36  # 3h

    # Volatility estimator
    atr_lookback: int = 14

    # Regime filters (anti-chop)
    er_lookback_bars: int = 48  # 4h on 5m
    er_min: float = 0.18
    drift_lookback_bars: int = 72  # 6h
    drift_min_abs_bps: float = 80.0

    # Guard rails
    max_trades_per_day: int = 6
