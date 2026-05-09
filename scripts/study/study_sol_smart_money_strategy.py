#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
from dataclasses import dataclass
from typing import Callable, Iterable, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai.dataset import FeatureRow  # noqa: E402
from train_sol_ai_baseline import load_dataset_csv  # noqa: E402


@dataclass(frozen=True)
class EventStat:
    name: str
    count: int
    long_avg_net_bps: float
    short_avg_net_bps: float
    best_side: str
    best_avg_net_bps: float


@dataclass(frozen=True)
class StrategyResult:
    name: str
    trades: int
    long_trades: int
    short_trades: int
    total_net_bps: float
    avg_net_bps: float
    win_rate: float


def _mean(values: Iterable[float]) -> float:
    vals = list(values)
    return sum(vals) / len(vals) if vals else 0.0


def _event_stats(rows: List[FeatureRow], name: str, predicate: Callable[[FeatureRow], bool]) -> EventStat:
    subset = [row for row in rows if predicate(row)]
    long_avg = _mean(row.long_ret_12_net_bps for row in subset)
    short_avg = _mean(row.short_ret_12_net_bps for row in subset)
    best_side = "long" if long_avg >= short_avg else "short"
    best_avg = max(long_avg, short_avg)
    return EventStat(
        name=name,
        count=len(subset),
        long_avg_net_bps=long_avg,
        short_avg_net_bps=short_avg,
        best_side=best_side,
        best_avg_net_bps=best_avg,
    )


def _strategy_result(rows: List[FeatureRow], name: str, signal_fn: Callable[[FeatureRow], str | None]) -> StrategyResult:
    realized: List[float] = []
    long_trades = 0
    short_trades = 0
    for row in rows:
        side = signal_fn(row)
        if side == "long":
            long_trades += 1
            realized.append(row.long_ret_12_net_bps)
        elif side == "short":
            short_trades += 1
            realized.append(row.short_ret_12_net_bps)
    wins = sum(1 for x in realized if x > 0)
    trades = len(realized)
    total = sum(realized)
    return StrategyResult(
        name=name,
        trades=trades,
        long_trades=long_trades,
        short_trades=short_trades,
        total_net_bps=total,
        avg_net_bps=(total / trades) if trades else 0.0,
        win_rate=(wins / trades) if trades else 0.0,
    )


def _write_event_csv(path: str, stats: List[EventStat], strategies: List[StrategyResult]) -> None:
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type", "name", "count_or_trades", "long_avg_net_bps", "short_avg_net_bps", "best_side_or_win_rate", "best_avg_or_total"])
        for stat in stats:
            w.writerow(
                [
                    "event",
                    stat.name,
                    stat.count,
                    f"{stat.long_avg_net_bps:.8f}",
                    f"{stat.short_avg_net_bps:.8f}",
                    stat.best_side,
                    f"{stat.best_avg_net_bps:.8f}",
                ]
            )
        for strat in strategies:
            w.writerow(
                [
                    "strategy",
                    strat.name,
                    strat.trades,
                    f"{strat.avg_net_bps:.8f}",
                    "",
                    f"{strat.win_rate:.8f}",
                    f"{strat.total_net_bps:.8f}",
                ]
            )


def main() -> int:
    p = argparse.ArgumentParser(description="Historical study for SOL smart-money proxy events and prototype strategies.")
    p.add_argument("--dataset-csv", required=True)
    p.add_argument("--report-md", required=True)
    p.add_argument("--event-csv", required=True)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.report_md), exist_ok=True)
    os.makedirs(os.path.dirname(args.event_csv), exist_ok=True)

    rows = load_dataset_csv(args.dataset_csv)

    events = [
        ("bullish_sweep", lambda r: r.sm_bullish_sweep > 0),
        ("bearish_sweep", lambda r: r.sm_bearish_sweep > 0),
        ("displacement_up", lambda r: r.sm_displacement_up > 0),
        ("displacement_down", lambda r: r.sm_displacement_down > 0),
        ("bullish_fvg", lambda r: r.sm_bullish_fvg > 0),
        ("bearish_fvg", lambda r: r.sm_bearish_fvg > 0),
        ("choch_up", lambda r: r.sm_choch_up > 0),
        ("choch_down", lambda r: r.sm_choch_down > 0),
        ("sweep_plus_choch_up", lambda r: r.sm_bullish_sweep > 0 and r.sm_choch_up > 0),
        ("sweep_plus_choch_down", lambda r: r.sm_bearish_sweep > 0 and r.sm_choch_down > 0),
        ("disp_plus_bos_up", lambda r: r.sm_displacement_up > 0 and r.sm_bos_up > 0),
        ("disp_plus_bos_down", lambda r: r.sm_displacement_down > 0 and r.sm_bos_down > 0),
    ]
    stats = [_event_stats(rows, name, pred) for name, pred in events]
    stats.sort(key=lambda x: x.best_avg_net_bps, reverse=True)

    strategies = [
        _strategy_result(
            rows,
            "reversal_sweeps",
            lambda r: "long"
            if r.sm_bullish_sweep > 0 and r.sm_choch_up > 0
            else ("short" if r.sm_bearish_sweep > 0 and r.sm_choch_down > 0 else None),
        ),
        _strategy_result(
            rows,
            "continuation_displacement",
            lambda r: "long"
            if r.sm_displacement_up > 0 and r.sm_bos_up > 0
            else ("short" if r.sm_displacement_down > 0 and r.sm_bos_down > 0 else None),
        ),
        _strategy_result(
            rows,
            "sweeps_with_btc_alignment",
            lambda r: "long"
            if r.sm_bullish_sweep > 0 and r.btc_ret_12_bps > 0
            else ("short" if r.sm_bearish_sweep > 0 and r.btc_ret_12_bps < 0 else None),
        ),
        _strategy_result(
            rows,
            "choch_with_fvg",
            lambda r: "long"
            if r.sm_choch_up > 0 and r.sm_bullish_fvg > 0
            else ("short" if r.sm_choch_down > 0 and r.sm_bearish_fvg > 0 else None),
        ),
    ]
    strategies.sort(key=lambda x: x.avg_net_bps, reverse=True)

    _write_event_csv(args.event_csv, stats, strategies)

    with open(args.report_md, "w") as f:
        f.write("# SOL Historical Smart Money Study\n\n")
        f.write(f"- Dataset: `{args.dataset_csv}`\n")
        f.write(f"- Rows: `{len(rows)}`\n")
        f.write("\n## Event Expectancy\n\n")
        for stat in stats[:10]:
            f.write(
                f"- {stat.name}: count={stat.count} long_avg={stat.long_avg_net_bps:.2f}bps "
                f"short_avg={stat.short_avg_net_bps:.2f}bps best={stat.best_side} best_avg={stat.best_avg_net_bps:.2f}bps\n"
            )
        f.write("\n## Prototype Strategies\n\n")
        for strat in strategies:
            f.write(
                f"- {strat.name}: trades={strat.trades} long={strat.long_trades} short={strat.short_trades} "
                f"total={strat.total_net_bps:.2f}bps avg={strat.avg_net_bps:.2f}bps win_rate={strat.win_rate:.3f}\n"
            )
        f.write("\n## Takeaway\n\n")
        best_event = stats[0] if stats else None
        best_strat = strategies[0] if strategies else None
        if best_event is not None:
            f.write(
                f"- Best raw event in this run: `{best_event.name}` with `{best_event.best_side}` expectancy `{best_event.best_avg_net_bps:.2f}bps`.\n"
            )
        if best_strat is not None:
            f.write(
                f"- Best prototype strategy in this run: `{best_strat.name}` with `{best_strat.avg_net_bps:.2f}bps/trade`.\n"
            )
        f.write("- If the best strategy is still negative, the correct move is to discard these combinations or add better conditioning, not force a setup.\n")

    print(args.event_csv)
    print(args.report_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
