#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.exchanges.bybit_public import BybitPublicClient  # noqa: E402


def _utc_now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def main() -> int:
    p = argparse.ArgumentParser(description="Collect best bid/ask + spread bps snapshots from Bybit.")
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--category", default="linear", choices=["linear", "spot", "inverse", "option"])
    p.add_argument("--samples", type=int, default=120)
    p.add_argument("--sleep", type=float, default=1.0)
    p.add_argument("--out", default=os.path.join("/tmp", "bybit_spread_SOLUSDT.csv"))
    p.add_argument("--base-url", default="https://api.bybit.com")
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    client = BybitPublicClient(base_url=args.base_url)

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["ts_utc", "symbol", "bid", "ask", "mid", "spread", "spread_bps"],
        )
        w.writeheader()
        for _ in range(args.samples):
            ob = client.get_orderbook(symbol=args.symbol, category=args.category, limit=1)
            lst = ob["result"]["b"]
            ast = ob["result"]["a"]
            bid = float(lst[0][0])
            ask = float(ast[0][0])
            mid = (bid + ask) / 2.0
            spread = max(0.0, ask - bid)
            spread_bps = (spread / mid) * 10_000.0 if mid > 0 else 0.0

            w.writerow(
                {
                    "ts_utc": _utc_now_iso(),
                    "symbol": args.symbol,
                    "bid": f"{bid:.8f}",
                    "ask": f"{ask:.8f}",
                    "mid": f"{mid:.8f}",
                    "spread": f"{spread:.8f}",
                    "spread_bps": f"{spread_bps:.4f}",
                }
            )
            time.sleep(args.sleep)

    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
