#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai import evaluate_walk_forward_trade_filter, generate_walk_forward_splits  # noqa: E402
from yingflow.ai.model import write_trade_filter_predictions_csv  # noqa: E402
from train_sol_ai_baseline import load_dataset_csv  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Train and evaluate a SOL trade filter baseline.")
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
    split_results, predictions, overall = evaluate_walk_forward_trade_filter(rows, splits)
    write_trade_filter_predictions_csv(predictions, args.predictions_csv)

    with open(args.report_md, "w") as f:
        f.write("# SOL Trade Filter Report\n\n")
        f.write("- Model: `opportunity regressor + long/short regressors`\n")
        f.write("- Decision: trade only when predicted opportunity exceeds the train-selected threshold\n")
        f.write(f"- Dataset rows: `{len(rows)}`\n")
        f.write(f"- Walk-forward splits: `{int(overall['splits'])}`\n")
        f.write(f"- Predicted trades: `{int(overall['trades'])}`\n")
        f.write(f"- Long trades: `{int(overall['long_trades'])}`\n")
        f.write(f"- Short trades: `{int(overall['short_trades'])}`\n")
        f.write(f"- Total realized: `{overall['total_realized_bps']:.4f} bps`\n")
        f.write(f"- Avg realized per trade: `{overall['avg_realized_bps']:.4f} bps`\n")
        f.write(f"- Win rate: `{overall['win_rate']:.4f}`\n")
        f.write("\n## Per Split\n\n")
        for r in split_results:
            f.write(
                f"- Split {r.split_index}: thr={r.opportunity_threshold_bps:.1f} trades={r.predicted_trades} "
                f"long={r.long_trades} short={r.short_trades} total={r.total_realized_bps:.2f}bps "
                f"avg={r.avg_realized_bps:.2f}bps win_rate={r.win_rate:.3f}\n"
            )
        f.write("\n## Notes\n\n")
        f.write("- Objetivo aqui e reduzir overtrading, nao acertar direcao em toda barra.\n")
        f.write("- Se isso nao reduzir o dano, o proximo passo e microestrutura, nao mais tuning linear.\n")

    print(args.predictions_csv)
    print(args.report_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
