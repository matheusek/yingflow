#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.costs import Side, SlippageModel, estimate_round_trip_costs  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Quick round-trip cost estimator (fee+slippage+optional funding).")
    p.add_argument("--notional", type=float, default=10_000.0, help="Position notional in USDT.")
    p.add_argument("--side", choices=["long", "short"], default="long")
    p.add_argument("--taker-fee", type=float, default=0.00055, help="Fee fraction (0.00055 = 0.055%).")
    p.add_argument("--spread-bps", type=float, default=2.0, help="Bid-ask spread in bps.")
    p.add_argument("--slip-bps", type=float, default=0.0, help="Extra slippage bps per side (besides half-spread).")
    args = p.parse_args()

    costs = estimate_round_trip_costs(
        side=Side(args.side),
        entry_notional_usd=args.notional,
        exit_notional_usd=args.notional,
        entry_fee_rate=args.taker_fee,
        exit_fee_rate=args.taker_fee,
        entry_spread_bps=args.spread_bps,
        exit_spread_bps=args.spread_bps,
        slippage=SlippageModel(bps_per_side=args.slip_bps, include_half_spread=True),
        funding_events=(),
    )
    total_bps = costs.total_usd / args.notional * 10_000.0
    print(f"Total cost: {costs.total_usd:.4f} USDT ({total_bps:.2f} bps) on notional {args.notional:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
