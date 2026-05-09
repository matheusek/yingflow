#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
from typing import Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai.dataset import FeatureRow, build_feature_rows, load_kline_csv  # noqa: E402


LABEL_FIELDS = [
    "future_ret_3_bps",
    "future_ret_12_bps",
    "future_ret_24_bps",
    "long_ret_12_net_bps",
    "short_ret_12_net_bps",
    "best_side_12",
    "triple_barrier_long_12",
]


def _load_live_tail_rows(path: str) -> tuple[list[str], list[dict[str, str]]]:
    with open(path) as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def _supervised_rows_by_ts(
    kline_csv: str,
    *,
    horizon_bars: int,
    taker_fee: float,
    spread_bps: float,
) -> Dict[str, FeatureRow]:
    candles = load_kline_csv(kline_csv)
    rows = build_feature_rows(
        candles,
        horizon_bars=horizon_bars,
        fee_rate=taker_fee,
        spread_bps=spread_bps,
    )
    return {row.ts: row for row in rows}


def _write_csv(fieldnames: list[str], rows: list[dict[str, str]], path: str) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    p = argparse.ArgumentParser(description="Backfill future labels for a previously collected SOL live-tail dataset.")
    p.add_argument("--live-tail-csv", required=True)
    p.add_argument("--kline-csv", required=True)
    p.add_argument("--labeled-csv", required=True)
    p.add_argument("--promoted-csv", required=True, help="Only rows whose labels are now known.")
    p.add_argument("--report-md", required=True)
    p.add_argument("--horizon-bars", type=int, default=12)
    p.add_argument("--taker-fee", type=float, default=0.00055)
    p.add_argument("--spread-bps", type=float, default=1.17)
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.labeled_csv), exist_ok=True)
    os.makedirs(os.path.dirname(args.promoted_csv), exist_ok=True)
    os.makedirs(os.path.dirname(args.report_md), exist_ok=True)

    fieldnames, live_rows = _load_live_tail_rows(args.live_tail_csv)
    supervised_by_ts = _supervised_rows_by_ts(
        args.kline_csv,
        horizon_bars=args.horizon_bars,
        taker_fee=args.taker_fee,
        spread_bps=args.spread_bps,
    )

    missing_fields = [name for name in LABEL_FIELDS if name not in fieldnames]
    if missing_fields:
        fieldnames = fieldnames + missing_fields

    labeled_rows: List[dict[str, str]] = []
    promoted_rows: List[dict[str, str]] = []
    matched = 0

    for row in live_rows:
        out = dict(row)
        ts = row["ts"]
        sup = supervised_by_ts.get(ts)
        if sup is not None:
            matched += 1
            out["future_ret_3_bps"] = f"{sup.future_ret_3_bps:.8f}" if sup.future_ret_3_bps == sup.future_ret_3_bps else ""
            out["future_ret_12_bps"] = f"{sup.future_ret_12_bps:.8f}" if sup.future_ret_12_bps == sup.future_ret_12_bps else ""
            out["future_ret_24_bps"] = f"{sup.future_ret_24_bps:.8f}" if sup.future_ret_24_bps == sup.future_ret_24_bps else ""
            out["long_ret_12_net_bps"] = f"{sup.long_ret_12_net_bps:.8f}" if sup.long_ret_12_net_bps == sup.long_ret_12_net_bps else ""
            out["short_ret_12_net_bps"] = f"{sup.short_ret_12_net_bps:.8f}" if sup.short_ret_12_net_bps == sup.short_ret_12_net_bps else ""
            out["best_side_12"] = sup.best_side_12
            out["triple_barrier_long_12"] = str(sup.triple_barrier_long_12)
            promoted_rows.append(out.copy())
        labeled_rows.append(out)

    _write_csv(fieldnames, labeled_rows, args.labeled_csv)
    _write_csv(fieldnames, promoted_rows, args.promoted_csv)

    with open(args.report_md, "w") as f:
        f.write("# Live Tail Label Backfill Report\n\n")
        f.write(f"- Live tail source: `{args.live_tail_csv}`\n")
        f.write(f"- Kline source: `{args.kline_csv}`\n")
        f.write(f"- Input rows: `{len(live_rows)}`\n")
        f.write(f"- Rows with labels backfilled: `{matched}`\n")
        f.write(f"- Promoted rows written: `{len(promoted_rows)}`\n")
        f.write(f"- Labeled CSV: `{args.labeled_csv}`\n")
        f.write(f"- Promoted CSV: `{args.promoted_csv}`\n")
        f.write("\n## Notes\n\n")
        f.write("- Rows only promote when the kline now contains enough future bars to compute the labels.\n")
        f.write("- This is the bridge between live feature capture and supervised retraining.\n")

    print(args.labeled_csv)
    print(args.promoted_csv)
    print(args.report_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
