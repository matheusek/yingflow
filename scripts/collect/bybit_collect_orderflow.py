#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone
from typing import Dict, Optional, Set, Tuple

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.exchanges.bybit_public import BybitPublicClient  # noqa: E402
from yingflow.microstructure.orderbook import (  # noqa: E402
    estimate_impact_bps,
    orderbook_imbalance,
    parse_bybit_orderbook,
    spread_bps,
)
from yingflow.microstructure.trades import parse_bybit_recent_trades  # noqa: E402


def _utc_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def main() -> int:
    p = argparse.ArgumentParser(
        description="Collect Bybit recent trades + orderbook snapshots (order flow) to CSV."
    )
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--category", default="linear", choices=["linear", "spot", "inverse"])
    p.add_argument("--duration", type=int, default=600, help="Seconds to run.")
    p.add_argument("--poll", type=float, default=1.0, help="Seconds between polls.")
    p.add_argument("--trades-limit", type=int, default=1000)
    p.add_argument("--orderbook-limit", type=int, default=50)
    p.add_argument("--impact-notional", type=float, default=2000.0)
    p.add_argument("--imbalance-levels", type=int, default=10)
    p.add_argument(
        "--include-backfill",
        action="store_true",
        help="If set, include trades older than the collector start (not recommended for stats).",
    )
    p.add_argument(
        "--out-dir",
        default=os.path.join(ROOT, "data", "raw", "bybit_orderflow"),
    )
    p.add_argument("--base-url", default="https://api.bybit.com")
    p.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification for public API download.")
    args = p.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    ts_tag = datetime.now(tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    trades_path = os.path.join(args.out_dir, f"trades_{args.symbol}_{ts_tag}.csv")
    book_path = os.path.join(args.out_dir, f"orderbook_{args.symbol}_{ts_tag}.csv")

    client = BybitPublicClient(base_url=args.base_url, verify_ssl=not args.insecure)

    # Dedupe trades by execId; keep a small rolling set.
    seen: Set[str] = set()
    last_ts_ms: int = 0
    start_ts_ms: int = int(time.time() * 1000)

    start = time.time()

    with open(trades_path, "w", newline="") as ft, open(book_path, "w", newline="") as fb:
        tw = csv.DictWriter(
            ft,
            fieldnames=[
                "poll_ts_utc",
                "trade_ts_ms",
                "trade_ts_utc",
                "exec_id",
                "seq",
                "symbol",
                "side",
                "price",
                "size",
                "notional",
            ],
        )
        bw = csv.DictWriter(
            fb,
            fieldnames=[
                "poll_ts_utc",
                "symbol",
                "bid",
                "ask",
                "mid",
                "spread_bps",
                "imbalance_topN",
                "impact_buy_bps",
                "impact_sell_bps",
                "impact_levels_buy",
                "impact_levels_sell",
            ],
        )
        tw.writeheader()
        bw.writeheader()

        while True:
            now = time.time()
            if now - start >= args.duration:
                break

            poll_ts = _utc_iso()

            # 1) Trades
            trades_payload = client.get_recent_trades(
                symbol=args.symbol, category=args.category, limit=args.trades_limit
            )
            trades = parse_bybit_recent_trades(trades_payload)

            # write only unseen trades, increasing time.
            for t in trades:
                if not args.include_backfill and t.ts_ms < start_ts_ms:
                    continue
                if t.ts_ms < last_ts_ms:
                    continue
                if t.exec_id and t.exec_id in seen:
                    continue
                if t.exec_id:
                    seen.add(t.exec_id)
                last_ts_ms = max(last_ts_ms, t.ts_ms)
                tw.writerow(
                    {
                        "poll_ts_utc": poll_ts,
                        "trade_ts_ms": t.ts_ms,
                        "trade_ts_utc": datetime.fromtimestamp(
                            t.ts_ms / 1000, tz=timezone.utc
                        ).isoformat(),
                        "exec_id": t.exec_id or "",
                        "seq": "" if t.seq is None else str(t.seq),
                        "symbol": args.symbol,
                        "side": t.side,
                        "price": f"{t.price:.8f}",
                        "size": f"{t.size:.8f}",
                        "notional": f"{(t.price*t.size):.8f}",
                    }
                )

            # prevent unbounded growth
            if len(seen) > 50_000:
                seen = set(list(seen)[-10_000:])

            # 2) Orderbook metrics
            ob_payload = client.get_orderbook(
                symbol=args.symbol, category=args.category, limit=args.orderbook_limit
            )
            ob = parse_bybit_orderbook(ob_payload)

            sp = spread_bps(ob)
            imb = orderbook_imbalance(ob, levels=args.imbalance_levels)
            imp_buy, lv_buy = estimate_impact_bps(ob, side="buy", notional_usd=args.impact_notional)
            imp_sell, lv_sell = estimate_impact_bps(ob, side="sell", notional_usd=args.impact_notional)

            bw.writerow(
                {
                    "poll_ts_utc": poll_ts,
                    "symbol": args.symbol,
                    "bid": f"{ob.best_bid:.8f}",
                    "ask": f"{ob.best_ask:.8f}",
                    "mid": f"{ob.mid:.8f}",
                    "spread_bps": f"{sp:.6f}",
                    "imbalance_topN": f"{imb:.6f}",
                    "impact_buy_bps": f"{imp_buy:.6f}",
                    "impact_sell_bps": f"{imp_sell:.6f}",
                    "impact_levels_buy": str(lv_buy),
                    "impact_levels_sell": str(lv_sell),
                }
            )

            time.sleep(max(0.0, args.poll))

    print(trades_path)
    print(book_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
