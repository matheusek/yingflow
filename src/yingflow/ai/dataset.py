from __future__ import annotations

import csv
import math
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from statistics import mean
from typing import Dict, List, Optional, Sequence, Tuple

from yingflow.costs import Side, SlippageModel, estimate_round_trip_costs
from yingflow.microstructure import aggression_features, imbalance_features, tape_speed_features
from yingflow.smart_money import SmartMoneyState, confirmed_swing_points, displacement_features
from yingflow.smart_money import fair_value_gap_features, liquidity_sweep_features
from yingflow.system.features import (
    atr,
    close_return_bps,
    drift_bps,
    frac_to_bps,
    kaufman_er,
    range_bps_over_lookback,
    true_range,
)
from yingflow.system.types import Candle

from .walkforward import WalkForwardSplit, generate_walk_forward_splits


@dataclass(frozen=True)
class FeatureRow:
    ts: str
    close: float
    volume: float
    turnover: float
    ret_1_bps: float
    ret_3_bps: float
    ret_12_bps: float
    ret_24_bps: float
    range_12_bps: float
    range_24_bps: float
    atr_14_bps: float
    realized_vol_12_bps: float
    realized_vol_24_bps: float
    volume_ratio_12: float
    volume_ratio_48: float
    turnover_ratio_12: float
    turnover_ratio_48: float
    vwap_dist_12_bps: float
    vwap_dist_24_bps: float
    efficiency_12: float
    efficiency_24: float
    drift_12_bps: float
    drift_24_bps: float
    close_pos_1: float
    upper_wick_frac: float
    lower_wick_frac: float
    hour_sin: float
    hour_cos: float
    dow_sin: float
    dow_cos: float
    btc_ret_1_bps: float
    btc_ret_12_bps: float
    eth_ret_1_bps: float
    eth_ret_12_bps: float
    sol_vs_btc_ret_12_bps: float
    sol_vs_eth_ret_12_bps: float
    funding_rate_bps: float
    funding_rate_rolling_3_bps: float
    oi_level: float
    oi_delta_1_bps: float
    oi_delta_12_bps: float
    sm_bullish_sweep: float
    sm_bearish_sweep: float
    sm_displacement_up: float
    sm_displacement_down: float
    sm_bullish_fvg: float
    sm_bearish_fvg: float
    sm_bos_up: float
    sm_bos_down: float
    sm_choch_up: float
    sm_choch_down: float
    ms_has_window: float
    ms_book_imbalance: float
    ms_trade_imbalance: float
    ms_signed_notional: float
    ms_buy_ratio: float
    ms_spread_bps: float
    ms_impact_buy_2000_bps: float
    ms_impact_sell_2000_bps: float
    ms_depth_levels_used_2k: float
    ms_trades_per_second: float
    ms_volume_per_second: float
    ms_notional_per_second: float
    future_ret_3_bps: float
    future_ret_12_bps: float
    future_ret_24_bps: float
    long_ret_12_net_bps: float
    short_ret_12_net_bps: float
    best_side_12: str
    triple_barrier_long_12: int


def load_kline_csv(path: str) -> List[Candle]:
    candles: List[Candle] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            candles.append(
                Candle(
                    ts=datetime.fromisoformat(row["timestamp_utc"]),
                    o=float(row["open"]),
                    h=float(row["high"]),
                    l=float(row["low"]),
                    c=float(row["close"]),
                    v=float(row.get("volume", "0") or "0"),
                    turnover=float(row.get("turnover", "0") or "0"),
                )
            )
    candles.sort(key=lambda x: x.ts)
    return candles


def write_feature_rows_csv(rows: Sequence[FeatureRow], path: str) -> None:
    if not rows:
        raise ValueError("No rows to write.")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(asdict(rows[0]).keys()))
        w.writeheader()
        for row in rows:
            data = asdict(row)
            for key, value in list(data.items()):
                if isinstance(value, float):
                    data[key] = f"{value:.8f}"
            w.writerow(data)


def build_research_dataset(
    candles: Sequence[Candle],
    *,
    horizon_bars: int = 12,
    fee_rate: float = 0.00055,
    spread_bps: float = 1.17,
    btc_candles: Optional[Sequence[Candle]] = None,
    eth_candles: Optional[Sequence[Candle]] = None,
    funding_by_ts: Optional[Dict[str, float]] = None,
    open_interest_by_ts: Optional[Dict[str, float]] = None,
    trades_by_bar_end: Optional[Dict[str, List[dict]]] = None,
    books_by_bar_end: Optional[Dict[str, dict]] = None,
    train_size: int = 2_016,
    test_size: int = 576,
    step_size: int = 288,
    embargo: int = 12,
) -> Tuple[List[FeatureRow], List[WalkForwardSplit], Dict[str, object]]:
    rows = build_feature_rows(
        candles,
        horizon_bars=horizon_bars,
        fee_rate=fee_rate,
        spread_bps=spread_bps,
        btc_candles=btc_candles,
        eth_candles=eth_candles,
        funding_by_ts=funding_by_ts,
        open_interest_by_ts=open_interest_by_ts,
        trades_by_bar_end=trades_by_bar_end,
        books_by_bar_end=books_by_bar_end,
    )
    splits = generate_walk_forward_splits(
        len(rows),
        train_size=train_size,
        test_size=test_size,
        step_size=step_size,
        embargo=embargo,
    )
    summary = summarize_feature_rows(rows, splits=splits)
    return rows, splits, summary


def build_live_tail_dataset(
    candles: Sequence[Candle],
    *,
    tail_bars: int = 24,
    fee_rate: float = 0.00055,
    spread_bps: float = 1.17,
    btc_candles: Optional[Sequence[Candle]] = None,
    eth_candles: Optional[Sequence[Candle]] = None,
    funding_by_ts: Optional[Dict[str, float]] = None,
    open_interest_by_ts: Optional[Dict[str, float]] = None,
    trades_by_bar_end: Optional[Dict[str, List[dict]]] = None,
    books_by_bar_end: Optional[Dict[str, dict]] = None,
) -> Tuple[List[FeatureRow], Dict[str, object]]:
    rows = build_feature_rows(
        candles,
        horizon_bars=1,
        fee_rate=fee_rate,
        spread_bps=spread_bps,
        btc_candles=btc_candles,
        eth_candles=eth_candles,
        funding_by_ts=funding_by_ts,
        open_interest_by_ts=open_interest_by_ts,
        trades_by_bar_end=trades_by_bar_end,
        books_by_bar_end=books_by_bar_end,
        label_mode="tail",
        tail_bars=tail_bars,
    )
    summary = summarize_live_tail_rows(rows)
    return rows, summary


def build_feature_rows(
    candles: Sequence[Candle],
    *,
    horizon_bars: int = 12,
    fee_rate: float = 0.00055,
    spread_bps: float = 1.17,
    btc_candles: Optional[Sequence[Candle]] = None,
    eth_candles: Optional[Sequence[Candle]] = None,
    funding_by_ts: Optional[Dict[str, float]] = None,
    open_interest_by_ts: Optional[Dict[str, float]] = None,
    trades_by_bar_end: Optional[Dict[str, List[dict]]] = None,
    books_by_bar_end: Optional[Dict[str, dict]] = None,
    label_mode: str = "supervised",
    tail_bars: int = 24,
) -> List[FeatureRow]:
    if horizon_bars <= 0:
        raise ValueError("horizon_bars must be positive.")
    if len(candles) < 80 + max(1, horizon_bars):
        return []
    if label_mode not in {"supervised", "tail"}:
        raise ValueError("label_mode must be 'supervised' or 'tail'.")

    rows: List[FeatureRow] = []
    round_trip_cost_bps = _estimate_round_trip_cost_bps(
        fee_rate=fee_rate,
        spread_bps=spread_bps,
    )
    btc_by_ts = _candles_by_ts(btc_candles or [])
    eth_by_ts = _candles_by_ts(eth_candles or [])
    funding_by_ts = funding_by_ts or {}
    open_interest_by_ts = open_interest_by_ts or {}
    trades_by_bar_end = trades_by_bar_end or {}
    books_by_bar_end = books_by_bar_end or {}
    funding_history: List[float] = []
    oi_history: List[float] = []
    sm_rows = _precompute_smart_money_rows(candles)

    start_idx = 48
    end_idx = len(candles) - horizon_bars if label_mode == "supervised" else len(candles)
    if label_mode == "tail":
        start_idx = max(start_idx, len(candles) - max(1, int(tail_bars)))

    for i in range(start_idx, end_idx):
        hist = candles[: i + 1]
        cur = candles[i]
        future = candles[i + 1 : i + 1 + horizon_bars] if label_mode == "supervised" else []
        if label_mode == "supervised" and len(future) < horizon_bars:
            continue

        ret_1 = close_return_bps(candles[i - 1].c, cur.c)
        ret_3 = close_return_bps(candles[i - 3].c, cur.c)
        ret_12 = close_return_bps(candles[i - 12].c, cur.c)
        ret_24 = close_return_bps(candles[i - 24].c, cur.c)
        range_12 = _must(range_bps_over_lookback(hist, 12))
        range_24 = _must(range_bps_over_lookback(hist, 24))
        atr_14_raw = _must(atr(hist, 14))
        atr_14_bps = frac_to_bps(atr_14_raw / cur.c)
        rv12 = _realized_vol_bps(candles, i, 12)
        rv24 = _realized_vol_bps(candles, i, 24)
        vol_ratio_12 = _ratio(cur.v, _mean_volume(candles, i, 12))
        vol_ratio_48 = _ratio(cur.v, _mean_volume(candles, i, 48))
        turn_ratio_12 = _ratio(cur.turnover, _mean_turnover(candles, i, 12))
        turn_ratio_48 = _ratio(cur.turnover, _mean_turnover(candles, i, 48))
        vwap_dist_12 = _rolling_vwap_dist_bps(candles, i, 12)
        vwap_dist_24 = _rolling_vwap_dist_bps(candles, i, 24)
        er12 = _must(kaufman_er([c.c for c in candles[i - 11 : i + 1]]))
        er24 = _must(kaufman_er([c.c for c in candles[i - 23 : i + 1]]))
        drift12 = _must(drift_bps([c.c for c in candles[i - 11 : i + 1]]))
        drift24 = _must(drift_bps([c.c for c in candles[i - 23 : i + 1]]))
        close_pos, upper_wick, lower_wick = _bar_shape(cur)
        hour_sin, hour_cos = _cyclical(cur.ts.hour, 24)
        dow_sin, dow_cos = _cyclical(cur.ts.weekday(), 7)
        ts_key = cur.ts.isoformat()

        btc_ret_1, btc_ret_12 = _external_returns_bps(btc_by_ts, cur.ts, bars_back=12)
        eth_ret_1, eth_ret_12 = _external_returns_bps(eth_by_ts, cur.ts, bars_back=12)
        rel_btc = ret_12 - btc_ret_12
        rel_eth = ret_12 - eth_ret_12

        funding_bps = funding_by_ts.get(ts_key, 0.0) * 10_000.0
        funding_history.append(funding_bps)
        if len(funding_history) > 3:
            funding_history.pop(0)
        funding_roll3 = mean(funding_history) if funding_history else 0.0

        oi_level = open_interest_by_ts.get(ts_key, oi_history[-1] if oi_history else 0.0)
        oi_history.append(oi_level)
        if len(oi_history) > 64:
            oi_history.pop(0)
        oi_delta_1 = _series_change_bps(oi_history, 1)
        oi_delta_12 = _series_change_bps(oi_history, 12)

        sm_row = sm_rows[i]

        bar_end_key = _bar_end_iso(cur.ts)
        ms_features = _microstructure_window_features(
            trades_by_bar_end.get(bar_end_key, []),
            books_by_bar_end.get(bar_end_key),
        )

        fut3 = close_return_bps(cur.c, candles[i + 3].c) if i + 3 < len(candles) else float("nan")
        fut12 = close_return_bps(cur.c, candles[i + 12].c) if i + 12 < len(candles) else float("nan")
        fut24 = close_return_bps(cur.c, candles[i + 24].c) if i + 24 < len(candles) else float("nan")
        long_net = (fut12 - round_trip_cost_bps) if fut12 == fut12 else float("nan")
        short_net = (-fut12 - round_trip_cost_bps) if fut12 == fut12 else float("nan")
        best_side = "flat"
        barrier = 0
        if label_mode == "supervised":
            if long_net > 0 and long_net > short_net:
                best_side = "long"
            elif short_net > 0 and short_net > long_net:
                best_side = "short"
            barrier = _triple_barrier_label(
                entry_price=cur.c,
                future=future,
                take_profit_bps=max(atr_14_bps * 1.5, 18.0),
                stop_bps=max(atr_14_bps * 1.0, 12.0),
            )
        else:
            best_side = "unknown"

        rows.append(
            FeatureRow(
                ts=cur.ts.isoformat(),
                close=cur.c,
                volume=cur.v,
                turnover=cur.turnover,
                ret_1_bps=ret_1,
                ret_3_bps=ret_3,
                ret_12_bps=ret_12,
                ret_24_bps=ret_24,
                range_12_bps=range_12,
                range_24_bps=range_24,
                atr_14_bps=atr_14_bps,
                realized_vol_12_bps=rv12,
                realized_vol_24_bps=rv24,
                volume_ratio_12=vol_ratio_12,
                volume_ratio_48=vol_ratio_48,
                turnover_ratio_12=turn_ratio_12,
                turnover_ratio_48=turn_ratio_48,
                vwap_dist_12_bps=vwap_dist_12,
                vwap_dist_24_bps=vwap_dist_24,
                efficiency_12=er12,
                efficiency_24=er24,
                drift_12_bps=drift12,
                drift_24_bps=drift24,
                close_pos_1=close_pos,
                upper_wick_frac=upper_wick,
                lower_wick_frac=lower_wick,
                hour_sin=hour_sin,
                hour_cos=hour_cos,
                dow_sin=dow_sin,
                dow_cos=dow_cos,
                btc_ret_1_bps=btc_ret_1,
                btc_ret_12_bps=btc_ret_12,
                eth_ret_1_bps=eth_ret_1,
                eth_ret_12_bps=eth_ret_12,
                sol_vs_btc_ret_12_bps=rel_btc,
                sol_vs_eth_ret_12_bps=rel_eth,
                funding_rate_bps=funding_bps,
                funding_rate_rolling_3_bps=funding_roll3,
                oi_level=oi_level,
                oi_delta_1_bps=oi_delta_1,
                oi_delta_12_bps=oi_delta_12,
                sm_bullish_sweep=sm_row["sm_bullish_sweep"],
                sm_bearish_sweep=sm_row["sm_bearish_sweep"],
                sm_displacement_up=sm_row["sm_displacement_up"],
                sm_displacement_down=sm_row["sm_displacement_down"],
                sm_bullish_fvg=sm_row["sm_bullish_fvg"],
                sm_bearish_fvg=sm_row["sm_bearish_fvg"],
                sm_bos_up=sm_row["sm_bos_up"],
                sm_bos_down=sm_row["sm_bos_down"],
                sm_choch_up=sm_row["sm_choch_up"],
                sm_choch_down=sm_row["sm_choch_down"],
                ms_has_window=ms_features["ms_has_window"],
                ms_book_imbalance=ms_features["ms_book_imbalance"],
                ms_trade_imbalance=ms_features["ms_trade_imbalance"],
                ms_signed_notional=ms_features["ms_signed_notional"],
                ms_buy_ratio=ms_features["ms_buy_ratio"],
                ms_spread_bps=ms_features["ms_spread_bps"],
                ms_impact_buy_2000_bps=ms_features["ms_impact_buy_2000_bps"],
                ms_impact_sell_2000_bps=ms_features["ms_impact_sell_2000_bps"],
                ms_depth_levels_used_2k=ms_features["ms_depth_levels_used_2k"],
                ms_trades_per_second=ms_features["ms_trades_per_second"],
                ms_volume_per_second=ms_features["ms_volume_per_second"],
                ms_notional_per_second=ms_features["ms_notional_per_second"],
                future_ret_3_bps=fut3,
                future_ret_12_bps=fut12,
                future_ret_24_bps=fut24,
                long_ret_12_net_bps=long_net,
                short_ret_12_net_bps=short_net,
                best_side_12=best_side,
                triple_barrier_long_12=barrier,
            )
        )
    return rows


def summarize_feature_rows(
    rows: Sequence[FeatureRow],
    *,
    splits: Sequence[WalkForwardSplit],
) -> Dict[str, object]:
    if not rows:
        return {
            "rows": 0,
            "triple_barrier_counts": {},
            "best_side_counts": {},
            "avg_future_ret_12_bps": None,
            "avg_long_ret_12_net_bps": None,
            "avg_short_ret_12_net_bps": None,
            "walk_forward_splits": 0,
        }

    barrier_counts = {-1: 0, 0: 0, 1: 0}
    side_counts = {"long": 0, "short": 0, "flat": 0}
    for row in rows:
        barrier_counts[row.triple_barrier_long_12] += 1
        side_counts[row.best_side_12] += 1

    return {
        "rows": len(rows),
        "start_ts": rows[0].ts,
        "end_ts": rows[-1].ts,
        "triple_barrier_counts": barrier_counts,
        "best_side_counts": side_counts,
        "avg_future_ret_12_bps": mean(r.future_ret_12_bps for r in rows),
        "avg_long_ret_12_net_bps": mean(r.long_ret_12_net_bps for r in rows),
        "avg_short_ret_12_net_bps": mean(r.short_ret_12_net_bps for r in rows),
        "microstructure_covered_rows": sum(1 for r in rows if r.ms_has_window > 0),
        "bullish_sweeps": sum(int(r.sm_bullish_sweep) for r in rows),
        "bearish_sweeps": sum(int(r.sm_bearish_sweep) for r in rows),
        "walk_forward_splits": len(splits),
    }


def summarize_live_tail_rows(rows: Sequence[FeatureRow]) -> Dict[str, object]:
    if not rows:
        return {"rows": 0, "microstructure_covered_rows": 0}
    return {
        "rows": len(rows),
        "start_ts": rows[0].ts,
        "end_ts": rows[-1].ts,
        "microstructure_covered_rows": sum(1 for r in rows if r.ms_has_window > 0),
        "bullish_sweeps": sum(int(r.sm_bullish_sweep) for r in rows),
        "bearish_sweeps": sum(int(r.sm_bearish_sweep) for r in rows),
    }


def _triple_barrier_label(
    *,
    entry_price: float,
    future: Sequence[Candle],
    take_profit_bps: float,
    stop_bps: float,
) -> int:
    tp = entry_price * (1.0 + take_profit_bps / 10_000.0)
    stop = entry_price * (1.0 - stop_bps / 10_000.0)
    for bar in future:
        hit_stop = bar.l <= stop
        hit_tp = bar.h >= tp
        # Conservative tie-break: if both are touched in the same bar, count as stop.
        if hit_stop:
            return -1
        if hit_tp:
            return 1
    return 0


def _estimate_round_trip_cost_bps(*, fee_rate: float, spread_bps: float) -> float:
    costs = estimate_round_trip_costs(
        side=Side.LONG,
        entry_notional_usd=10_000.0,
        exit_notional_usd=10_000.0,
        entry_fee_rate=fee_rate,
        exit_fee_rate=fee_rate,
        entry_spread_bps=spread_bps,
        exit_spread_bps=spread_bps,
        slippage=SlippageModel(bps_per_side=0.0, include_half_spread=True),
        funding_events=(),
    )
    return costs.total_usd / 10_000.0 * 10_000.0


def _must(value: Optional[float]) -> float:
    if value is None:
        raise ValueError("Expected a value, got None.")
    return float(value)


def _mean_volume(candles: Sequence[Candle], i: int, lookback: int) -> float:
    return mean(c.v for c in candles[i - lookback + 1 : i + 1])


def _mean_turnover(candles: Sequence[Candle], i: int, lookback: int) -> float:
    return mean(c.turnover for c in candles[i - lookback + 1 : i + 1])


def _ratio(x: float, denom: float) -> float:
    return (x / denom) if denom > 0 else 0.0


def _realized_vol_bps(candles: Sequence[Candle], i: int, lookback: int) -> float:
    rets = [close_return_bps(candles[j - 1].c, candles[j].c) for j in range(i - lookback + 1, i + 1)]
    mu = mean(rets)
    var = sum((x - mu) ** 2 for x in rets) / len(rets)
    return math.sqrt(var)


def _rolling_vwap_dist_bps(candles: Sequence[Candle], i: int, lookback: int) -> float:
    win = candles[i - lookback + 1 : i + 1]
    total_volume = sum(c.v for c in win)
    if total_volume <= 0:
        return 0.0
    vwap = sum(c.turnover for c in win) / total_volume
    return close_return_bps(vwap, candles[i].c)


def _bar_shape(candle: Candle) -> Tuple[float, float, float]:
    bar_range = candle.h - candle.l
    if bar_range <= 0:
        return 0.5, 0.0, 0.0
    close_pos = (candle.c - candle.l) / bar_range
    upper_wick = (candle.h - max(candle.o, candle.c)) / bar_range
    lower_wick = (min(candle.o, candle.c) - candle.l) / bar_range
    return close_pos, upper_wick, lower_wick


def _cyclical(value: int, period: int) -> Tuple[float, float]:
    angle = 2.0 * math.pi * (float(value) / float(period))
    return math.sin(angle), math.cos(angle)


def load_funding_csv(path: str) -> Dict[str, float]:
    rows: Dict[str, float] = {}
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            rows[row["timestamp_utc"]] = float(row["funding_rate"])
    return rows


def load_open_interest_csv(path: str) -> Dict[str, float]:
    rows: Dict[str, float] = {}
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            rows[row["timestamp_utc"]] = float(row["open_interest"])
    return rows


def load_trades_csv_by_bar_end(path: str) -> Dict[str, List[dict]]:
    grouped: Dict[str, List[dict]] = {}
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            ts = datetime.fromtimestamp(int(row["trade_ts_ms"]) / 1000.0, tz=datetime.fromisoformat(row["trade_ts_utc"]).tzinfo)
            key = _bar_end_iso(_floor_5m(ts))
            grouped.setdefault(key, []).append(row)
    return grouped


def load_orderbook_csv_by_bar_end(path: str) -> Dict[str, dict]:
    grouped: Dict[str, dict] = {}
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            ts = datetime.fromisoformat(row["poll_ts_utc"])
            key = _bar_end_iso(_floor_5m(ts))
            grouped[key] = row
    return grouped


def _candles_by_ts(candles: Sequence[Candle]) -> Dict[str, Candle]:
    return {c.ts.isoformat(): c for c in candles}


def _external_returns_bps(candles_by_ts: Dict[str, Candle], ts: datetime, *, bars_back: int) -> Tuple[float, float]:
    cur = candles_by_ts.get(ts.isoformat())
    if cur is None:
        return 0.0, 0.0
    # rely on wall-clock because all series use 5m bars
    ts_prev_1 = datetime.fromtimestamp(ts.timestamp() - 300, tz=ts.tzinfo)
    ts_prev_n = datetime.fromtimestamp(ts.timestamp() - (300 * bars_back), tz=ts.tzinfo)
    c1 = candles_by_ts.get(ts_prev_1.isoformat())
    c12 = candles_by_ts.get(ts_prev_n.isoformat())
    ret_1 = close_return_bps(c1.c, cur.c) if c1 is not None else 0.0
    ret_n = close_return_bps(c12.c, cur.c) if c12 is not None else 0.0
    return ret_1, ret_n


def _series_change_bps(values: Sequence[float], steps_back: int) -> float:
    if len(values) <= steps_back:
        return 0.0
    prev = float(values[-1 - steps_back])
    cur = float(values[-1])
    if prev <= 0 or cur <= 0:
        return 0.0
    return math.log(cur / prev) * 10_000.0


def _floor_5m(ts: datetime) -> datetime:
    return ts.replace(minute=(ts.minute // 5) * 5, second=0, microsecond=0)


def _bar_end_iso(ts: datetime) -> str:
    return (ts + timedelta(minutes=5)).isoformat()


def _microstructure_window_features(trades: Sequence[dict], book: Optional[dict]) -> Dict[str, float]:
    features = {
        "ms_has_window": 0.0,
        "ms_book_imbalance": 0.0,
        "ms_trade_imbalance": 0.0,
        "ms_signed_notional": 0.0,
        "ms_buy_ratio": 0.0,
        "ms_spread_bps": 0.0,
        "ms_impact_buy_2000_bps": 0.0,
        "ms_impact_sell_2000_bps": 0.0,
        "ms_depth_levels_used_2k": 0.0,
        "ms_trades_per_second": 0.0,
        "ms_volume_per_second": 0.0,
        "ms_notional_per_second": 0.0,
    }
    if book is not None:
        features["ms_has_window"] = 1.0
        features["ms_book_imbalance"] = float(book.get("imbalance_topN", 0.0) or 0.0)
        features["ms_spread_bps"] = float(book.get("spread_bps", 0.0) or 0.0)
        features["ms_impact_buy_2000_bps"] = float(book.get("impact_buy_bps", 0.0) or 0.0)
        features["ms_impact_sell_2000_bps"] = float(book.get("impact_sell_bps", 0.0) or 0.0)
        buy_levels = float(book.get("impact_levels_buy", 0.0) or 0.0)
        sell_levels = float(book.get("impact_levels_sell", 0.0) or 0.0)
        features["ms_depth_levels_used_2k"] = buy_levels + sell_levels
    if trades:
        features["ms_has_window"] = 1.0
        agg = aggression_features(trades)
        imb = imbalance_features(trades=trades)
        tape = tape_speed_features(trades)
        features["ms_trade_imbalance"] = imb["trade_imbalance"]
        features["ms_signed_notional"] = agg["signed_notional"]
        features["ms_buy_ratio"] = agg["buy_ratio"]
        features["ms_trades_per_second"] = tape["trades_per_second"]
        features["ms_volume_per_second"] = tape["volume_per_second"]
        features["ms_notional_per_second"] = tape["notional_per_second"]
    return features


def _precompute_smart_money_rows(candles: Sequence[Candle]) -> List[Dict[str, float]]:
    state = SmartMoneyState()
    swings = confirmed_swing_points(candles)
    swings_by_index: Dict[int, List[tuple[str, float]]] = {}
    for swing in swings:
        swings_by_index.setdefault(swing.index, []).append((swing.kind, swing.price))
    rows: List[Dict[str, float]] = []
    for i in range(len(candles)):
        for kind, price in swings_by_index.get(i, []):
            if kind == "high":
                state = SmartMoneyState(
                    last_swing_high=price,
                    last_swing_low=state.last_swing_low,
                    last_break_direction=state.last_break_direction,
                )
            else:
                state = SmartMoneyState(
                    last_swing_high=state.last_swing_high,
                    last_swing_low=price,
                    last_break_direction=state.last_break_direction,
                )
        sweep = liquidity_sweep_features(candles, i=i)
        disp = displacement_features(candles, i=i)
        fvg = fair_value_gap_features(candles, i=i)
        cur = candles[i]
        bos_up = 1.0 if state.last_swing_high is not None and cur.c > state.last_swing_high else 0.0
        bos_down = 1.0 if state.last_swing_low is not None and cur.c < state.last_swing_low else 0.0
        choch_up = 1.0 if bos_up and state.last_break_direction < 0 else 0.0
        choch_down = 1.0 if bos_down and state.last_break_direction > 0 else 0.0
        if bos_up:
            state = SmartMoneyState(state.last_swing_high, state.last_swing_low, 1)
        elif bos_down:
            state = SmartMoneyState(state.last_swing_high, state.last_swing_low, -1)
        rows.append(
            {
                "sm_bullish_sweep": sweep["bullish_sweep"],
                "sm_bearish_sweep": sweep["bearish_sweep"],
                "sm_displacement_up": disp["displacement_up"],
                "sm_displacement_down": disp["displacement_down"],
                "sm_bullish_fvg": fvg["bullish_fvg"],
                "sm_bearish_fvg": fvg["bearish_fvg"],
                "sm_bos_up": bos_up,
                "sm_bos_down": bos_down,
                "sm_choch_up": choch_up,
                "sm_choch_down": choch_down,
            }
        )
    return rows
