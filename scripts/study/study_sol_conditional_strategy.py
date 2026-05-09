#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass
from typing import Callable, Iterable, List, Optional

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


@dataclass(frozen=True)
class ConditionalResult:
    name: str
    coverage: int
    long_trades: int
    short_trades: int
    total_net_bps: float
    avg_net_bps: float
    win_rate: float
    coverage_with_micro: int


@dataclass(frozen=True)
class RowLite:
    sm_displacement_up: float
    sm_displacement_down: float
    sm_bos_up: float
    sm_bos_down: float
    sm_bullish_sweep: float
    sm_bearish_sweep: float
    sm_bullish_fvg: float
    sm_bearish_fvg: float
    efficiency_12: float
    realized_vol_12_bps: float
    btc_ret_12_bps: float
    drift_12_bps: float
    sol_vs_btc_ret_12_bps: float
    sol_vs_eth_ret_12_bps: float
    oi_delta_12_bps: float
    ms_has_window: float
    ms_trade_imbalance: float
    ms_buy_ratio: float
    long_ret_12_net_bps: float
    short_ret_12_net_bps: float


def _mean(values: Iterable[float]) -> float:
    vals = list(values)
    return sum(vals) / len(vals) if vals else 0.0


def _evaluate(
    rows: List[RowLite],
    name: str,
    signal_fn: Callable[[RowLite], Optional[str]],
) -> ConditionalResult:
    realized: List[float] = []
    selected: List[FeatureRow] = []
    long_trades = 0
    short_trades = 0
    for row in rows:
        side = signal_fn(row)
        if side == "long":
            long_trades += 1
            realized.append(row.long_ret_12_net_bps)
            selected.append(row)
        elif side == "short":
            short_trades += 1
            realized.append(row.short_ret_12_net_bps)
            selected.append(row)
    wins = sum(1 for x in realized if x > 0)
    trades = len(realized)
    total = sum(realized)
    return ConditionalResult(
        name=name,
        coverage=trades,
        long_trades=long_trades,
        short_trades=short_trades,
        total_net_bps=total,
        avg_net_bps=(total / trades) if trades else 0.0,
        win_rate=(wins / trades) if trades else 0.0,
        coverage_with_micro=sum(1 for row in selected if row.ms_has_window > 0),
    )


def main() -> int:
    p = argparse.ArgumentParser(description="Study conditional SOL strategies using smart money, regime, cross-asset, and microstructure filters.")
    p.add_argument("--dataset-csv", required=True)
    p.add_argument("--report-md", required=True)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.report_md), exist_ok=True)
    rows = _load_rows(args.dataset_csv)

    strategies = [
        _evaluate(
            rows,
            "trend_displacement_btc_aligned",
            lambda r: "long"
            if r.sm_displacement_up > 0 and r.sm_bos_up > 0 and r.btc_ret_12_bps > 0 and r.drift_12_bps > 0
            else (
                "short"
                if r.sm_displacement_down > 0 and r.sm_bos_down > 0 and r.btc_ret_12_bps < 0 and r.drift_12_bps < 0
                else None
            ),
        ),
        _evaluate(
            rows,
            "sweep_reversal_with_regime_filter",
            lambda r: "long"
            if r.sm_bullish_sweep > 0 and r.efficiency_12 < 0.35 and r.realized_vol_12_bps > 10
            else (
                "short"
                if r.sm_bearish_sweep > 0 and r.efficiency_12 < 0.35 and r.realized_vol_12_bps > 10
                else None
            ),
        ),
        _evaluate(
            rows,
            "fvg_continuation_with_relative_strength",
            lambda r: "long"
            if r.sm_bullish_fvg > 0 and r.sol_vs_btc_ret_12_bps > 0 and r.sol_vs_eth_ret_12_bps > 0
            else (
                "short"
                if r.sm_bearish_fvg > 0 and r.sol_vs_btc_ret_12_bps < 0 and r.sol_vs_eth_ret_12_bps < 0
                else None
            ),
        ),
        _evaluate(
            rows,
            "oi_expansion_trend",
            lambda r: "long"
            if r.sm_bos_up > 0 and r.oi_delta_12_bps > 5 and r.btc_ret_12_bps > 0
            else (
                "short"
                if r.sm_bos_down > 0 and r.oi_delta_12_bps > 5 and r.btc_ret_12_bps < 0
                else None
            ),
        ),
        _evaluate(
            rows,
            "microstructure_absorption_template",
            lambda r: "long"
            if r.ms_has_window > 0 and r.ms_trade_imbalance < -0.1 and r.sm_bullish_sweep > 0
            else (
                "short"
                if r.ms_has_window > 0 and r.ms_trade_imbalance > 0.1 and r.sm_bearish_sweep > 0
                else None
            ),
        ),
        _evaluate(
            rows,
            "microstructure_momentum_template",
            lambda r: "long"
            if r.ms_has_window > 0 and r.ms_trade_imbalance > 0.1 and r.ms_buy_ratio > 0.55 and r.sm_displacement_up > 0
            else (
                "short"
                if r.ms_has_window > 0 and r.ms_trade_imbalance < -0.1 and r.ms_buy_ratio < 0.45 and r.sm_displacement_down > 0
                else None
            ),
        ),
    ]
    strategies.sort(key=lambda x: x.avg_net_bps, reverse=True)

    with open(args.report_md, "w") as f:
        f.write("# SOL Conditional Strategy Study\n\n")
        f.write(f"- Dataset: `{args.dataset_csv}`\n")
        f.write(f"- Rows: `{len(rows)}`\n")
        f.write("\n## Ranked Conditions\n\n")
        for strat in strategies:
            f.write(
                f"- {strat.name}: trades={strat.coverage} long={strat.long_trades} short={strat.short_trades} "
                f"avg={strat.avg_net_bps:.2f}bps total={strat.total_net_bps:.2f}bps "
                f"win_rate={strat.win_rate:.3f} micro_rows={strat.coverage_with_micro}\n"
            )
        f.write("\n## Interpretation\n\n")
        if strategies:
            best = strategies[0]
            f.write(
                f"- Best current conditional template: `{best.name}` with `{best.avg_net_bps:.2f}bps/trade` over `{best.coverage}` trades.\n"
            )
        f.write("- Templates with `micro_rows=0` are ready for future data but cannot validate microstructure yet.\n")
        f.write("- If all templates stay negative, the next move is stronger conditioning or discarding the setup family.\n")

    print(args.report_md)
    return 0


def _load_rows(path: str) -> List[RowLite]:
    out: List[RowLite] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            out.append(
                RowLite(
                    sm_displacement_up=_to_float(row.get("sm_displacement_up", "")),
                    sm_displacement_down=_to_float(row.get("sm_displacement_down", "")),
                    sm_bos_up=_to_float(row.get("sm_bos_up", "")),
                    sm_bos_down=_to_float(row.get("sm_bos_down", "")),
                    sm_bullish_sweep=_to_float(row.get("sm_bullish_sweep", "")),
                    sm_bearish_sweep=_to_float(row.get("sm_bearish_sweep", "")),
                    sm_bullish_fvg=_to_float(row.get("sm_bullish_fvg", "")),
                    sm_bearish_fvg=_to_float(row.get("sm_bearish_fvg", "")),
                    efficiency_12=_to_float(row.get("efficiency_12", "")),
                    realized_vol_12_bps=_to_float(row.get("realized_vol_12_bps", "")),
                    btc_ret_12_bps=_to_float(row.get("btc_ret_12_bps", "")),
                    drift_12_bps=_to_float(row.get("drift_12_bps", "")),
                    sol_vs_btc_ret_12_bps=_to_float(row.get("sol_vs_btc_ret_12_bps", "")),
                    sol_vs_eth_ret_12_bps=_to_float(row.get("sol_vs_eth_ret_12_bps", "")),
                    oi_delta_12_bps=_to_float(row.get("oi_delta_12_bps", "")),
                    ms_has_window=_to_float(row.get("ms_has_window", "")),
                    ms_trade_imbalance=_to_float(row.get("ms_trade_imbalance", "")),
                    ms_buy_ratio=_to_float(row.get("ms_buy_ratio", "")),
                    long_ret_12_net_bps=_to_float(row.get("long_ret_12_net_bps", "")),
                    short_ret_12_net_bps=_to_float(row.get("short_ret_12_net_bps", "")),
                )
            )
    return out


def _to_float(value: str) -> float:
    if value is None or value == "":
        return 0.0
    return float(value)


if __name__ == "__main__":
    raise SystemExit(main())
