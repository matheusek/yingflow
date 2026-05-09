#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai import build_research_dataset, write_feature_rows_csv  # noqa: E402
from yingflow.ai.dataset import (  # noqa: E402
    load_funding_csv,
    load_kline_csv,
    load_open_interest_csv,
    load_orderbook_csv_by_bar_end,
    load_trades_csv_by_bar_end,
)


def main() -> int:
    p = argparse.ArgumentParser(description="Build a SOL AI research dataset from Bybit kline CSV.")
    p.add_argument("--kline-csv", required=True)
    p.add_argument("--dataset-csv", required=True)
    p.add_argument("--report-md", required=True)
    p.add_argument("--horizon-bars", type=int, default=12)
    p.add_argument("--taker-fee", type=float, default=0.00055)
    p.add_argument("--spread-bps", type=float, default=1.17)
    p.add_argument("--btc-kline-csv")
    p.add_argument("--eth-kline-csv")
    p.add_argument("--funding-csv")
    p.add_argument("--open-interest-csv")
    p.add_argument("--trades-csv")
    p.add_argument("--orderbook-csv")
    p.add_argument("--train-size", type=int, default=2016, help="Bars in each train window.")
    p.add_argument("--test-size", type=int, default=576, help="Bars in each test window.")
    p.add_argument("--step-size", type=int, default=288, help="Bars to advance between splits.")
    p.add_argument("--embargo", type=int, default=12)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.dataset_csv), exist_ok=True)
    os.makedirs(os.path.dirname(args.report_md), exist_ok=True)

    candles = load_kline_csv(args.kline_csv)
    btc_candles = load_kline_csv(args.btc_kline_csv) if args.btc_kline_csv else None
    eth_candles = load_kline_csv(args.eth_kline_csv) if args.eth_kline_csv else None
    funding_by_ts = load_funding_csv(args.funding_csv) if args.funding_csv else None
    open_interest_by_ts = load_open_interest_csv(args.open_interest_csv) if args.open_interest_csv else None
    trades_by_bar_end = load_trades_csv_by_bar_end(args.trades_csv) if args.trades_csv else None
    books_by_bar_end = load_orderbook_csv_by_bar_end(args.orderbook_csv) if args.orderbook_csv else None
    rows, splits, summary = build_research_dataset(
        candles,
        horizon_bars=args.horizon_bars,
        fee_rate=args.taker_fee,
        spread_bps=args.spread_bps,
        btc_candles=btc_candles,
        eth_candles=eth_candles,
        funding_by_ts=funding_by_ts,
        open_interest_by_ts=open_interest_by_ts,
        trades_by_bar_end=trades_by_bar_end,
        books_by_bar_end=books_by_bar_end,
        train_size=args.train_size,
        test_size=args.test_size,
        step_size=args.step_size,
        embargo=args.embargo,
    )
    write_feature_rows_csv(rows, args.dataset_csv)

    with open(args.report_md, "w") as f:
        f.write("# SOL AI Dataset Report\n\n")
        f.write(f"- Source bars: `{len(candles)}`\n")
        f.write(f"- Dataset rows: `{summary['rows']}`\n")
        f.write(f"- Time span: `{summary['start_ts']}` -> `{summary['end_ts']}`\n")
        f.write(f"- Horizon: `{args.horizon_bars}` bars\n")
        f.write(f"- Walk-forward splits: `{summary['walk_forward_splits']}`\n")
        f.write(f"- Avg future ret 12 bars: `{summary['avg_future_ret_12_bps']:.4f} bps`\n")
        f.write(f"- Avg long net ret 12 bars: `{summary['avg_long_ret_12_net_bps']:.4f} bps`\n")
        f.write(f"- Avg short net ret 12 bars: `{summary['avg_short_ret_12_net_bps']:.4f} bps`\n")
        f.write(f"- Microstructure-covered rows: `{summary['microstructure_covered_rows']}`\n")
        f.write("\n## Class Balance\n\n")
        f.write(f"- Triple barrier long: `{summary['triple_barrier_counts']}`\n")
        f.write(f"- Best side 12 bars: `{summary['best_side_counts']}`\n")
        f.write(f"- Bullish sweeps: `{summary['bullish_sweeps']}`\n")
        f.write(f"- Bearish sweeps: `{summary['bearish_sweeps']}`\n")
        f.write("\n## Walk-forward Windows\n\n")
        for idx, split in enumerate(splits, start=1):
            f.write(
                f"- Split {idx}: train[{split.train_start}:{split.train_end}] "
                f"test[{split.test_start}:{split.test_end}]\n"
            )
        f.write("\n## Notes\n\n")
        f.write("- Features use only current and past candles.\n")
        f.write("- Net labels subtract taker fee plus half-spread on both sides.\n")
        f.write("- Triple barrier uses a conservative tie-break: stop wins if stop and target hit in the same bar.\n")

    print(args.dataset_csv)
    print(args.report_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
