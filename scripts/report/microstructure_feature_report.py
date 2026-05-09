#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
from statistics import mean

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.microstructure import aggression_features, tape_speed_features  # noqa: E402


def _load_rows(path: str) -> list[dict]:
    with open(path) as f:
        return list(csv.DictReader(f))


def main() -> int:
    p = argparse.ArgumentParser(description="Summarize objective microstructure features from orderflow CSVs.")
    p.add_argument("--trades-csv", required=True)
    p.add_argument("--orderbook-csv", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    trades = _load_rows(args.trades_csv)
    books = _load_rows(args.orderbook_csv)
    if not books:
        raise ValueError("orderbook csv is empty")

    spreads = [float(book["spread_bps"]) for book in books]
    imbs = [float(book["imbalance_topN"]) for book in books]
    impacts = [float(book["impact_buy_bps"]) for book in books]
    depth_levels = [float(book["impact_levels_buy"]) + float(book["impact_levels_sell"]) for book in books]
    aggression = aggression_features(trades)
    tape = tape_speed_features(trades)

    os.makedirs(os.path.dirname(args.out_md), exist_ok=True)
    with open(args.out_md, "w") as f:
        f.write("# SOL Microstructure Feature Report\n\n")
        f.write(f"- Trades source: `{args.trades_csv}`\n")
        f.write(f"- Orderbook source: `{args.orderbook_csv}`\n\n")
        f.write("## Window Features\n\n")
        f.write(f"- mean_spread_bps: `{mean(spreads):.6f}`\n")
        f.write(f"- mean_depth_levels_used_2k: `{mean(depth_levels):.6f}`\n")
        f.write(f"- mean_book_imbalance: `{mean(imbs):.6f}`\n")
        f.write(f"- mean_impact_buy_2000_bps: `{mean(impacts):.6f}`\n")
        f.write(f"- trades_per_second: `{tape['trades_per_second']:.6f}`\n")
        f.write(f"- volume_per_second: `{tape['volume_per_second']:.6f}`\n")
        f.write(f"- notional_per_second: `{tape['notional_per_second']:.6f}`\n")
        f.write(f"- signed_notional: `{aggression['signed_notional']:.6f}`\n")
        f.write(f"- buy_ratio: `{aggression['buy_ratio']:.6f}`\n")
        f.write("\n## Interpretation\n\n")
        f.write("- Aqui ja entram `spread`, `depth`, `imbalance`, `impact`, `agressao` e `tape speed` como features numericas.\n")
        f.write("- O proximo passo e alinhar janelas de trades e book ao timestamp do kline para usar isso no dataset supervisonado.\n")
    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
