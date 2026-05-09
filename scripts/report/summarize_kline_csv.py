#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
import statistics
from typing import List, Tuple


def _pct(sorted_vals, p: float) -> float:
    if not sorted_vals:
        return float("nan")
    i = int(round((len(sorted_vals) - 1) * p))
    return sorted_vals[i]


def _safe_log(x: float) -> float:
    return math.log(x) if x > 0 else float("nan")


def main() -> int:
    p = argparse.ArgumentParser(description="Summarize basic stats from a kline OHLCV CSV.")
    p.add_argument("path")
    args = p.parse_args()

    closes: List[float] = []
    ranges_bps: List[float] = []
    rets_bps: List[float] = []
    ts: List[str] = []

    with open(args.path) as f:
        r = csv.DictReader(f)
        prev_close = None
        for row in r:
            o = float(row["open"])
            h = float(row["high"])
            l = float(row["low"])
            c = float(row["close"])
            ts.append(row["timestamp_utc"])
            closes.append(c)

            mid = (h + l) / 2.0 if (h + l) > 0 else c
            rng = max(0.0, h - l)
            rng_bps = (rng / mid) * 10_000.0 if mid > 0 else 0.0
            ranges_bps.append(rng_bps)

            if prev_close is not None and prev_close > 0 and c > 0:
                r_log = _safe_log(c / prev_close)
                rets_bps.append(r_log * 10_000.0)
            prev_close = c

    ranges_s = sorted(ranges_bps)
    rets_s = sorted(rets_bps)

    print(f"from={ts[0]} to={ts[-1]}")
    print(f"bars={len(closes)}")
    print(f"range_bps mean={sum(ranges_bps)/len(ranges_bps):.3f} median={statistics.median(ranges_bps):.3f} p95={_pct(ranges_s,0.95):.3f}")
    if rets_bps:
        mean_ret = sum(rets_bps) / len(rets_bps)
        stdev_ret = statistics.pstdev(rets_bps)
        print(f"ret_bps mean={mean_ret:.4f} stdev={stdev_ret:.4f} p05={_pct(rets_s,0.05):.4f} p95={_pct(rets_s,0.95):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

