#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai import write_feature_rows_csv  # noqa: E402
from yingflow.ai.dataset import (  # noqa: E402
    build_live_tail_dataset,
    load_funding_csv,
    load_kline_csv,
    load_open_interest_csv,
    load_orderbook_csv_by_bar_end,
    load_trades_csv_by_bar_end,
)


def main() -> int:
    p = argparse.ArgumentParser(description="Build a SOL live-tail feature dataset without future labels.")
    p.add_argument("--kline-csv", required=True)
    p.add_argument("--dataset-csv", required=True)
    p.add_argument("--report-md", required=True)
    p.add_argument("--tail-bars", type=int, default=24)
    p.add_argument("--taker-fee", type=float, default=0.00055)
    p.add_argument("--spread-bps", type=float, default=1.17)
    p.add_argument("--btc-kline-csv")
    p.add_argument("--eth-kline-csv")
    p.add_argument("--funding-csv")
    p.add_argument("--open-interest-csv")
    p.add_argument("--trades-csv")
    p.add_argument("--orderbook-csv")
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

    rows, summary = build_live_tail_dataset(
        candles,
        tail_bars=args.tail_bars,
        fee_rate=args.taker_fee,
        spread_bps=args.spread_bps,
        btc_candles=btc_candles,
        eth_candles=eth_candles,
        funding_by_ts=funding_by_ts,
        open_interest_by_ts=open_interest_by_ts,
        trades_by_bar_end=trades_by_bar_end,
        books_by_bar_end=books_by_bar_end,
    )
    write_feature_rows_csv(rows, args.dataset_csv)

    with open(args.report_md, "w") as f:
        f.write("# SOL Live Tail Dataset Report\n\n")
        f.write(f"- Source bars: `{len(candles)}`\n")
        f.write(f"- Tail rows: `{summary['rows']}`\n")
        f.write(f"- Time span: `{summary['start_ts']}` -> `{summary['end_ts']}`\n")
        f.write(f"- Microstructure-covered rows: `{summary['microstructure_covered_rows']}`\n")
        f.write(f"- Bullish sweeps: `{summary['bullish_sweeps']}`\n")
        f.write(f"- Bearish sweeps: `{summary['bearish_sweeps']}`\n")
        f.write("\n## Notes\n\n")
        f.write("- These rows intentionally keep future-label fields as NaN/unknown for live usage.\n")
        f.write("- This is the correct path for testing microstructure on the most recent bars before labels exist.\n")

    print(args.dataset_csv)
    print(args.report_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
