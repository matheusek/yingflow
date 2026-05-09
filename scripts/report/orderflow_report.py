#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Deque, Dict, List, Tuple


def _pct(sorted_vals: List[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    i = int(round((len(sorted_vals) - 1) * p))
    return sorted_vals[i]


def _fmt(x: float, nd: int = 4) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "nan"
    return f"{x:.{nd}f}"


def _load_trades(path: str) -> List[dict]:
    out = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            out.append(row)
    return out


def _load_book(path: str) -> List[dict]:
    out = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            out.append(row)
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Generate a microstructure/orderflow report from collected CSVs.")
    p.add_argument("--trades-csv", required=True)
    p.add_argument("--orderbook-csv", required=True)
    p.add_argument("--out-md", required=True)
    p.add_argument("--window-s", type=int, default=60, help="Window in seconds for trade imbalance stats.")
    args = p.parse_args()

    trades = _load_trades(args.trades_csv)
    books = _load_book(args.orderbook_csv)

    # Orderbook stats
    sp = [float(r["spread_bps"]) for r in books]
    imb = [float(r["imbalance_topN"]) for r in books]
    imp_buy = [float(r["impact_buy_bps"]) for r in books]
    imp_sell = [float(r["impact_sell_bps"]) for r in books]

    sp_s = sorted(sp)
    imp_s = sorted([(a + b) / 2.0 for a, b in zip(imp_buy, imp_sell)])
    imb_s = sorted(imb)

    # Trade flow: compute rolling imbalance on notional over window_s.
    # We'll use trade_ts_ms; trades are already in chronological order from collector.
    q: Deque[Tuple[int, float]] = deque()  # (ts_ms, signed_notional)
    buy_notional = 0.0
    sell_notional = 0.0
    imbs: List[float] = []

    def flush_old(now_ms: int) -> None:
        nonlocal buy_notional, sell_notional
        cutoff = now_ms - args.window_s * 1000
        while q and q[0][0] < cutoff:
            ts, sn = q.popleft()
            if sn > 0:
                buy_notional -= sn
            else:
                sell_notional -= -sn

    for row in trades:
        ts_ms = int(row["trade_ts_ms"])
        side = row["side"].lower()
        notional = float(row["notional"])
        signed = notional if side == "buy" else -notional
        q.append((ts_ms, signed))
        if signed > 0:
            buy_notional += signed
        else:
            sell_notional += -signed
        flush_old(ts_ms)
        denom = buy_notional + sell_notional
        if denom > 0:
            imbs.append((buy_notional - sell_notional) / denom)

    imbs_s = sorted(imbs)

    # Basic activity metrics
    if trades:
        t0 = int(trades[0]["trade_ts_ms"])
        t1 = int(trades[-1]["trade_ts_ms"])
        dur_s = max(1.0, (t1 - t0) / 1000.0)
    else:
        dur_s = float("nan")

    total_notional = sum(float(r["notional"]) for r in trades) if trades else 0.0
    trades_per_s = (len(trades) / dur_s) if trades and dur_s == dur_s else float("nan")
    notional_per_s = (total_notional / dur_s) if trades and dur_s == dur_s else float("nan")

    md: List[str] = []
    md.append("# Study 003: SOLUSDT Order Flow (Bybit) – Microstructure Report")
    md.append("")
    md.append(f"Trades file: `{args.trades_csv}`")
    md.append(f"Orderbook file: `{args.orderbook_csv}`")
    md.append("")
    md.append("## Activity")
    md.append("")
    md.append(f"- trades={len(trades)} duration_s={_fmt(dur_s,2)} trades_per_s={_fmt(trades_per_s,4)}")
    md.append(f"- total_notional={_fmt(total_notional,2)} notional_per_s={_fmt(notional_per_s,2)}")
    md.append("")
    md.append("## Spread / Impact / Imbalance (orderbook snapshots)")
    md.append("")
    md.append(
        f"- spread_bps mean={_fmt(sum(sp)/len(sp),6)} median={_fmt(statistics.median(sp),6)} p95={_fmt(_pct(sp_s,0.95),6)}"
    )
    md.append(
        f"- impact_bps(avg buy/sell, notional=collector setting) mean={_fmt(sum(imp_s)/len(imp_s),6)} p95={_fmt(_pct(imp_s,0.95),6)}"
    )
    md.append(
        f"- book_imbalance_topN mean={_fmt(sum(imb)/len(imb),6)} median={_fmt(statistics.median(imb),6)} p05={_fmt(_pct(imb_s,0.05),6)} p95={_fmt(_pct(imb_s,0.95),6)}"
    )
    md.append("")
    md.append(f"## Trade Imbalance (rolling {args.window_s}s, notional-based)")
    md.append("")
    if imbs:
        md.append(
            f"- imbalance mean={_fmt(sum(imbs)/len(imbs),6)} median={_fmt(statistics.median(imbs),6)} p05={_fmt(_pct(imbs_s,0.05),6)} p95={_fmt(_pct(imbs_s,0.95),6)}"
        )
    else:
        md.append("- no trades found.")
    md.append("")
    md.append("## Notes")
    md.append("")
    md.append("- Isso ainda nao e edge: e baseline de microestrutura para calibrar slippage, filtros e horarios.")
    md.append("- Proximo passo: coletar 1-3 dias (varios horarios) e medir estabilidade por regime/volatilidade.")

    with open(args.out_md, "w") as f:
        f.write("\n".join(md).rstrip() + "\n")

    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

