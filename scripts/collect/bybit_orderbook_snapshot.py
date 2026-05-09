#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.exchanges.bybit_public import BybitPublicClient  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Fetch a single Bybit orderbook snapshot (V5 public).")
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--category", default="linear", choices=["linear", "spot", "inverse", "option"])
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--out", default=None)
    p.add_argument("--base-url", default="https://api.bybit.com")
    args = p.parse_args()

    client = BybitPublicClient(base_url=args.base_url)
    payload = client.get_orderbook(symbol=args.symbol, category=args.category, limit=args.limit)

    if args.out is None:
        ts = datetime.now(tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        args.out = os.path.join(ROOT, "data", "raw", f"bybit_orderbook_{args.symbol}_{ts}.json")

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(payload, f, indent=2, sort_keys=True)

    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
