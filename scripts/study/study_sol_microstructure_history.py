#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
from typing import Iterable, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _mean(values: Iterable[float]) -> float:
    vals = list(values)
    return sum(vals) / len(vals) if vals else 0.0


def main() -> int:
    p = argparse.ArgumentParser(description="Historical study of promoted SOL rows with microstructure coverage.")
    p.add_argument("--dataset-csv", required=True)
    p.add_argument("--report-md", required=True)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.report_md), exist_ok=True)
    rows = _load_rows(args.dataset_csv)
    covered = [r for r in rows if r["ms_has_window"] > 0]

    long_avg = _mean(r["long_ret_12_net_bps"] for r in covered)
    short_avg = _mean(r["short_ret_12_net_bps"] for r in covered)
    high_buy_ratio = [r for r in covered if r["ms_buy_ratio"] >= 0.55]
    high_sell_imb = [r for r in covered if r["ms_trade_imbalance"] <= -0.10]
    high_buy_imb = [r for r in covered if r["ms_trade_imbalance"] >= 0.10]

    with open(args.report_md, "w") as f:
        f.write("# SOL Historical Microstructure Study\n\n")
        f.write(f"- Dataset: `{args.dataset_csv}`\n")
        f.write(f"- Total rows: `{len(rows)}`\n")
        f.write(f"- Rows with microstructure coverage: `{len(covered)}`\n\n")
        f.write("## Raw Expectancy On Covered Rows\n\n")
        f.write(f"- long_avg_net_bps: `{long_avg:.2f}`\n")
        f.write(f"- short_avg_net_bps: `{short_avg:.2f}`\n")
        f.write("\n## Simple Cuts\n\n")
        f.write(
            f"- high_buy_ratio>=0.55: count={len(high_buy_ratio)} long_avg={_mean(r['long_ret_12_net_bps'] for r in high_buy_ratio):.2f} short_avg={_mean(r['short_ret_12_net_bps'] for r in high_buy_ratio):.2f}\n"
        )
        f.write(
            f"- trade_imbalance>=0.10: count={len(high_buy_imb)} long_avg={_mean(r['long_ret_12_net_bps'] for r in high_buy_imb):.2f} short_avg={_mean(r['short_ret_12_net_bps'] for r in high_buy_imb):.2f}\n"
        )
        f.write(
            f"- trade_imbalance<=-0.10: count={len(high_sell_imb)} long_avg={_mean(r['long_ret_12_net_bps'] for r in high_sell_imb):.2f} short_avg={_mean(r['short_ret_12_net_bps'] for r in high_sell_imb):.2f}\n"
        )
        f.write("\n## Takeaway\n\n")
        f.write("- This report only becomes meaningful as promoted microstructure rows accumulate.\n")
        f.write("- Right now it is the correct historical measurement path, but the current sample may still be too small.\n")

    print(args.report_md)
    return 0


def _load_rows(path: str) -> List[dict[str, float]]:
    rows: List[dict[str, float]] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append(
                {
                    "ms_has_window": _to_float(row.get("ms_has_window", "")),
                    "ms_buy_ratio": _to_float(row.get("ms_buy_ratio", "")),
                    "ms_trade_imbalance": _to_float(row.get("ms_trade_imbalance", "")),
                    "long_ret_12_net_bps": _to_float(row.get("long_ret_12_net_bps", "")),
                    "short_ret_12_net_bps": _to_float(row.get("short_ret_12_net_bps", "")),
                }
            )
    return rows


def _to_float(value: str) -> float:
    if value is None or value == "":
        return 0.0
    return float(value)


if __name__ == "__main__":
    raise SystemExit(main())
