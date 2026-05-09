#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import statistics


def _pct(sorted_vals, p: float) -> float:
    if not sorted_vals:
        return float("nan")
    i = int(round((len(sorted_vals) - 1) * p))
    return sorted_vals[i]


def main() -> int:
    p = argparse.ArgumentParser(description="Summarize funding_rate column from a Bybit funding CSV.")
    p.add_argument("path")
    args = p.parse_args()

    rates = []
    ts = []
    with open(args.path) as f:
        r = csv.DictReader(f)
        for row in r:
            ts.append(row["timestamp_utc"])
            rates.append(float(row["funding_rate"]))

    bps = [x * 10_000.0 for x in rates]
    bps_s = sorted(bps)

    print(f"n={len(bps)}")
    if ts:
        print(f"from={ts[0]} to={ts[-1]}")
    print(f"mean_bps={sum(bps)/len(bps):.6f}")
    print(f"median_bps={statistics.median(bps):.6f}")
    print(f"p05_bps={_pct(bps_s,0.05):.6f}")
    print(f"p95_bps={_pct(bps_s,0.95):.6f}")
    print(f"min_bps={min(bps):.6f} max_bps={max(bps):.6f}")
    print(f"sum_bps={sum(bps):.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

