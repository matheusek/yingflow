#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Dict, List

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.exchanges.bybit_public import BybitPublicClient  # noqa: E402


def _ms(dt: datetime) -> int:
    return int(dt.timestamp() * 1000)


def main() -> int:
    p = argparse.ArgumentParser(description="Download Bybit funding history (V5 public).")
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--category", default="linear", choices=["linear", "inverse"])
    p.add_argument("--days", type=int, default=60)
    p.add_argument("--out", default=os.path.join(ROOT, "data", "raw", "bybit_funding_SOLUSDT.csv"))
    p.add_argument("--base-url", default="https://api.bybit.com")
    p.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification for public API download.")
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    client = BybitPublicClient(base_url=args.base_url, verify_ssl=not args.insecure)

    end = datetime.now(tz=timezone.utc)
    start = end - timedelta(days=args.days)

    # API returns up to 200 records per call; we page backwards using endTime.
    rows: List[Dict[str, str]] = []
    end_ms = _ms(end)
    start_ms = _ms(start)

    while True:
        payload = client.get_funding_history(
            symbol=args.symbol,
            category=args.category,
            start_ms=None,  # only end_ms paging; avoids API "only startTime" error
            end_ms=end_ms,
            limit=200,
        )
        items = payload["result"]["list"]
        if not items:
            break

        # list items are dicts like {"symbol": "...", "fundingRate": "...", "fundingRateTimestamp": "..."}
        for it in items:
            ts_ms = int(it["fundingRateTimestamp"])
            if ts_ms < start_ms:
                continue
            rows.append(
                {
                    "timestamp_ms": str(ts_ms),
                    "timestamp_utc": datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).isoformat(),
                    "symbol": it.get("symbol", args.symbol),
                    "funding_rate": it["fundingRate"],
                }
            )

        oldest = min(int(it["fundingRateTimestamp"]) for it in items)
        if oldest <= start_ms:
            break
        # next page: endTime = oldest - 1ms
        end_ms = oldest - 1

    rows.sort(key=lambda r: int(r["timestamp_ms"]))

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["timestamp_ms", "timestamp_utc", "symbol", "funding_rate"])
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
