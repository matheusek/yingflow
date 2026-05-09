#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
from typing import List

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai import evaluate_walk_forward_baseline, generate_walk_forward_splits  # noqa: E402
from yingflow.ai.dataset import FeatureRow  # noqa: E402
from yingflow.ai.model import write_predictions_csv  # noqa: E402


def load_dataset_csv(path: str) -> List[FeatureRow]:
    rows: List[FeatureRow] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append(
                FeatureRow(
                    ts=row["ts"],
                    close=float(row["close"]),
                    volume=float(row["volume"]),
                    turnover=float(row["turnover"]),
                    ret_1_bps=float(row["ret_1_bps"]),
                    ret_3_bps=float(row["ret_3_bps"]),
                    ret_12_bps=float(row["ret_12_bps"]),
                    ret_24_bps=float(row["ret_24_bps"]),
                    range_12_bps=float(row["range_12_bps"]),
                    range_24_bps=float(row["range_24_bps"]),
                    atr_14_bps=float(row["atr_14_bps"]),
                    realized_vol_12_bps=float(row["realized_vol_12_bps"]),
                    realized_vol_24_bps=float(row["realized_vol_24_bps"]),
                    volume_ratio_12=float(row["volume_ratio_12"]),
                    volume_ratio_48=float(row["volume_ratio_48"]),
                    turnover_ratio_12=float(row["turnover_ratio_12"]),
                    turnover_ratio_48=float(row["turnover_ratio_48"]),
                    vwap_dist_12_bps=float(row["vwap_dist_12_bps"]),
                    vwap_dist_24_bps=float(row["vwap_dist_24_bps"]),
                    efficiency_12=float(row["efficiency_12"]),
                    efficiency_24=float(row["efficiency_24"]),
                    drift_12_bps=float(row["drift_12_bps"]),
                    drift_24_bps=float(row["drift_24_bps"]),
                    close_pos_1=float(row["close_pos_1"]),
                    upper_wick_frac=float(row["upper_wick_frac"]),
                    lower_wick_frac=float(row["lower_wick_frac"]),
                    hour_sin=float(row["hour_sin"]),
                    hour_cos=float(row["hour_cos"]),
                    dow_sin=float(row["dow_sin"]),
                    dow_cos=float(row["dow_cos"]),
                    btc_ret_1_bps=float(row["btc_ret_1_bps"]),
                    btc_ret_12_bps=float(row["btc_ret_12_bps"]),
                    eth_ret_1_bps=float(row["eth_ret_1_bps"]),
                    eth_ret_12_bps=float(row["eth_ret_12_bps"]),
                    sol_vs_btc_ret_12_bps=float(row["sol_vs_btc_ret_12_bps"]),
                    sol_vs_eth_ret_12_bps=float(row["sol_vs_eth_ret_12_bps"]),
                    funding_rate_bps=float(row["funding_rate_bps"]),
                    funding_rate_rolling_3_bps=float(row["funding_rate_rolling_3_bps"]),
                    oi_level=float(row["oi_level"]),
                    oi_delta_1_bps=float(row["oi_delta_1_bps"]),
                    oi_delta_12_bps=float(row["oi_delta_12_bps"]),
                    sm_bullish_sweep=float(row["sm_bullish_sweep"]),
                    sm_bearish_sweep=float(row["sm_bearish_sweep"]),
                    sm_displacement_up=float(row["sm_displacement_up"]),
                    sm_displacement_down=float(row["sm_displacement_down"]),
                    sm_bullish_fvg=float(row["sm_bullish_fvg"]),
                    sm_bearish_fvg=float(row["sm_bearish_fvg"]),
                    sm_bos_up=float(row["sm_bos_up"]),
                    sm_bos_down=float(row["sm_bos_down"]),
                    sm_choch_up=float(row["sm_choch_up"]),
                    sm_choch_down=float(row["sm_choch_down"]),
                    ms_has_window=float(row["ms_has_window"]),
                    ms_book_imbalance=float(row["ms_book_imbalance"]),
                    ms_trade_imbalance=float(row["ms_trade_imbalance"]),
                    ms_signed_notional=float(row["ms_signed_notional"]),
                    ms_buy_ratio=float(row["ms_buy_ratio"]),
                    ms_spread_bps=float(row["ms_spread_bps"]),
                    ms_impact_buy_2000_bps=float(row["ms_impact_buy_2000_bps"]),
                    ms_impact_sell_2000_bps=float(row["ms_impact_sell_2000_bps"]),
                    ms_depth_levels_used_2k=float(row["ms_depth_levels_used_2k"]),
                    ms_trades_per_second=float(row["ms_trades_per_second"]),
                    ms_volume_per_second=float(row["ms_volume_per_second"]),
                    ms_notional_per_second=float(row["ms_notional_per_second"]),
                    future_ret_3_bps=float(row["future_ret_3_bps"]),
                    future_ret_12_bps=float(row["future_ret_12_bps"]),
                    future_ret_24_bps=float(row["future_ret_24_bps"]),
                    long_ret_12_net_bps=float(row["long_ret_12_net_bps"]),
                    short_ret_12_net_bps=float(row["short_ret_12_net_bps"]),
                    best_side_12=row["best_side_12"],
                    triple_barrier_long_12=int(row["triple_barrier_long_12"]),
                )
            )
    return rows


def main() -> int:
    p = argparse.ArgumentParser(description="Train and evaluate a pure-Python SOL AI baseline.")
    p.add_argument("--dataset-csv", required=True)
    p.add_argument("--predictions-csv", required=True)
    p.add_argument("--report-md", required=True)
    p.add_argument("--train-size", type=int, default=2016)
    p.add_argument("--test-size", type=int, default=576)
    p.add_argument("--step-size", type=int, default=288)
    p.add_argument("--embargo", type=int, default=12)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.predictions_csv), exist_ok=True)
    os.makedirs(os.path.dirname(args.report_md), exist_ok=True)

    rows = load_dataset_csv(args.dataset_csv)
    splits = generate_walk_forward_splits(
        len(rows),
        train_size=args.train_size,
        test_size=args.test_size,
        step_size=args.step_size,
        embargo=args.embargo,
    )
    split_results, predictions, overall = evaluate_walk_forward_baseline(rows, splits)
    write_predictions_csv(predictions, args.predictions_csv)

    with open(args.report_md, "w") as f:
        f.write("# SOL AI Baseline Report\n\n")
        f.write("- Model: `pure-python linear SGD regressor for long/short net bps`\n")
        f.write("- Decision: choose best predicted side above train-selected threshold\n")
        f.write(f"- Dataset rows: `{len(rows)}`\n")
        f.write(f"- Walk-forward splits: `{int(overall['splits'])}`\n")
        f.write(f"- Trades: `{int(overall['trades'])}`\n")
        f.write(f"- Long trades: `{int(overall['long_trades'])}`\n")
        f.write(f"- Short trades: `{int(overall['short_trades'])}`\n")
        f.write(f"- Total realized: `{overall['total_realized_bps']:.4f} bps`\n")
        f.write(f"- Avg realized per trade: `{overall['avg_realized_bps']:.4f} bps`\n")
        f.write(f"- Win rate: `{overall['win_rate']:.4f}`\n")
        f.write("\n## Per Split\n\n")
        for r in split_results:
            f.write(
                f"- Split {r.split_index}: thr={r.threshold_bps:.1f} trades={r.trades} "
                f"long={r.long_trades} short={r.short_trades} total={r.total_realized_bps:.2f}bps "
                f"avg={r.avg_realized_bps:.2f}bps win_rate={r.win_rate:.3f}\n"
            )
        f.write("\n## Notes\n\n")
        f.write("- Isto e apenas baseline de pesquisa, nao modelo de producao.\n")
        f.write("- O threshold e escolhido dentro do treino para reduzir operacao em edge fraco.\n")
        f.write("- Sem microestrutura ao vivo; usa apenas contexto tabular alinhado no timestamp.\n")

    print(args.predictions_csv)
    print(args.report_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
