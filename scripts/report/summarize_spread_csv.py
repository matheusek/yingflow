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
    p = argparse.ArgumentParser(description="Summarize spread_bps column from a CSV.")
    p.add_argument("path")
    args = p.parse_args()

    bps = []
    with open(args.path) as f:
        r = csv.DictReader(f)
        for row in r:
            bps.append(float(row["spread_bps"]))

    bps_s = sorted(bps)
    print(f"n={len(bps)}")
    print(f"mean_bps={sum(bps)/len(bps):.4f}")
    print(f"median_bps={statistics.median(bps):.4f}")
    print(f"p05_bps={_pct(bps_s,0.05):.4f}")
    print(f"p95_bps={_pct(bps_s,0.95):.4f}")
    print(f"min_bps={min(bps):.4f} max_bps={max(bps):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

