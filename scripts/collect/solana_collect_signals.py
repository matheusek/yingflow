#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone
from statistics import median
from typing import List, Optional, Tuple

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.onchain.solana_rpc import SolanaRpcClient  # noqa: E402


def _utc_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _summarize_priority_fees_bpslike(fees: List[dict]) -> Tuple[Optional[float], Optional[float]]:
    """
    `prioritizationFee` is in micro-lamports per CU on many RPCs; unit isn't bps.
    We keep raw numbers and summarize median/p95 for regime detection (congestion proxy).
    """
    vals = []
    for it in fees:
        if "prioritizationFee" in it:
            vals.append(float(it["prioritizationFee"]))
    if not vals:
        return None, None
    vals.sort()
    p95 = vals[int(round((len(vals) - 1) * 0.95))]
    return median(vals), p95


def main() -> int:
    p = argparse.ArgumentParser(description="Collect lightweight Solana on-chain regime signals to CSV.")
    p.add_argument("--endpoint", default="https://api.mainnet-beta.solana.com")
    p.add_argument("--duration", type=int, default=600, help="Seconds to run.")
    p.add_argument("--poll", type=float, default=10.0, help="Seconds between polls.")
    p.add_argument("--perf-limit", type=int, default=1, help="Recent performance samples to pull.")
    p.add_argument("--out", default=os.path.join(ROOT, "data", "raw", "solana_signals.csv"))
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    rpc = SolanaRpcClient(endpoint=args.endpoint)

    start = time.time()
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "ts_utc",
                "sample_period_s",
                "num_transactions",
                "num_slots",
                "tps",
                "slots_per_s",
                "tx_per_slot",
                "prio_fee_median",
                "prio_fee_p95",
                "epoch",
                "slot_index",
                "absolute_slot",
            ],
        )
        w.writeheader()

        while True:
            if time.time() - start >= args.duration:
                break

            ts = _utc_iso()

            perf = rpc.get_recent_performance_samples(limit=args.perf_limit)
            # Use the newest sample (first item).
            s = perf[0] if perf else {"samplePeriodSecs": None, "numSlots": None, "numTransactions": None}
            sample_period = float(s["samplePeriodSecs"]) if s.get("samplePeriodSecs") is not None else float("nan")
            num_slots = float(s["numSlots"]) if s.get("numSlots") is not None else float("nan")
            num_tx = float(s["numTransactions"]) if s.get("numTransactions") is not None else float("nan")

            tps = (num_tx / sample_period) if sample_period and sample_period > 0 else float("nan")
            slots_per_s = (num_slots / sample_period) if sample_period and sample_period > 0 else float("nan")
            tx_per_slot = (num_tx / num_slots) if num_slots and num_slots > 0 else float("nan")

            # Priority fees (optional, endpoint may not support).
            prio_med = None
            prio_p95 = None
            try:
                prio = rpc.get_recent_prioritization_fees()
                prio_med, prio_p95 = _summarize_priority_fees_bpslike(prio)
            except Exception:
                # Keep blank if not available.
                pass

            epoch_info = rpc.get_epoch_info()

            w.writerow(
                {
                    "ts_utc": ts,
                    "sample_period_s": _safe_num(sample_period),
                    "num_transactions": _safe_num(num_tx),
                    "num_slots": _safe_num(num_slots),
                    "tps": _safe_num(tps),
                    "slots_per_s": _safe_num(slots_per_s),
                    "tx_per_slot": _safe_num(tx_per_slot),
                    "prio_fee_median": "" if prio_med is None else f"{prio_med:.6f}",
                    "prio_fee_p95": "" if prio_p95 is None else f"{prio_p95:.6f}",
                    "epoch": str(epoch_info.get("epoch", "")),
                    "slot_index": str(epoch_info.get("slotIndex", "")),
                    "absolute_slot": str(epoch_info.get("absoluteSlot", "")),
                }
            )

            time.sleep(max(0.0, args.poll))

    print(args.out)
    return 0


def _safe_num(x: float) -> str:
    if x != x:  # NaN
        return ""
    return f"{x:.6f}"


if __name__ == "__main__":
    raise SystemExit(main())
