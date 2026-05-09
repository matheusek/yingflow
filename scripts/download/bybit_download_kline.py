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
    p = argparse.ArgumentParser(description="Download Bybit kline history (V5 public) to CSV.")
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--category", default="linear", choices=["linear", "spot", "inverse"])
    p.add_argument("--interval", default="5", help="Bybit kline interval string (e.g. 1,3,5,15,60).")
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--out", default=os.path.join(ROOT, "data", "raw", "bybit_kline_SOLUSDT_5m_30d.csv"))
    p.add_argument("--base-url", default="https://api.bybit.com")
    p.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification for public API download.")
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    client = BybitPublicClient(base_url=args.base_url, verify_ssl=not args.insecure)

    end = datetime.now(tz=timezone.utc)
    start = end - timedelta(days=args.days)

    # Page backwards using end timestamp (API returns newest-first within [start,end]).
    start_ms = _ms(start)
    cur_end_ms = _ms(end)

    rows: List[Dict[str, str]] = []
    while True:
        payload = client.get_kline(
            symbol=args.symbol,
            category=args.category,
            interval=args.interval,
            start_ms=start_ms,
            end_ms=cur_end_ms,
            limit=200,
        )
        items = payload["result"]["list"]
        if not items:
            break

        for it in items:
            ts_ms = int(it[0])
            if ts_ms < start_ms:
                continue
            rows.append(
                {
                    "timestamp_ms": str(ts_ms),
                    "timestamp_utc": datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).isoformat(),
                    "open": it[1],
                    "high": it[2],
                    "low": it[3],
                    "close": it[4],
                    "volume": it[5],
                    "turnover": it[6],
                }
            )

        oldest = min(int(it[0]) for it in items)
        if oldest <= start_ms:
            break
        cur_end_ms = oldest - 1

    rows.sort(key=lambda r: int(r["timestamp_ms"]))

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "timestamp_ms",
                "timestamp_utc",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "turnover",
            ],
        )
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
