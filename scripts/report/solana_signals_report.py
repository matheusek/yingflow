#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
import statistics
from typing import List, Optional


def _pct(sorted_vals: List[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    i = int(round((len(sorted_vals) - 1) * p))
    return sorted_vals[i]


def _fmt(x: float, nd: int = 4) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "nan"
    return f"{x:.{nd}f}"


def _load_col(path: str, col: str) -> List[float]:
    vals: List[float] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            v = row.get(col, "")
            if v is None or v == "":
                continue
            vals.append(float(v))
    return vals


def main() -> int:
    p = argparse.ArgumentParser(description="Summarize Solana on-chain signals CSV.")
    p.add_argument("--csv", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    tps = _load_col(args.csv, "tps")
    txps = _load_col(args.csv, "tx_per_slot")
    slotsps = _load_col(args.csv, "slots_per_s")
    prio_med = _load_col(args.csv, "prio_fee_median")
    prio_p95 = _load_col(args.csv, "prio_fee_p95")

    def stats(name: str, v: List[float]) -> str:
        if not v:
            return f"- {name}: n=0"
        s = sorted(v)
        return (
            f"- {name}: n={len(v)} mean={_fmt(sum(v)/len(v),4)} median={_fmt(statistics.median(v),4)} "
            f"p05={_fmt(_pct(s,0.05),4)} p95={_fmt(_pct(s,0.95),4)} min={_fmt(min(v),4)} max={_fmt(max(v),4)}"
        )

    md = []
    md.append("# Study 004: Solana On-chain Signals (Regime Proxies)")
    md.append("")
    md.append(f"Fonte: `{args.csv}`")
    md.append("")
    md.append("## Cluster Activity")
    md.append("")
    md.append(stats("tps", tps))
    md.append(stats("slots_per_s", slotsps))
    md.append(stats("tx_per_slot", txps))
    md.append("")
    md.append("## Congestion (Priority Fee, unidade raw do RPC)")
    md.append("")
    md.append(stats("prio_fee_median", prio_med))
    md.append(stats("prio_fee_p95", prio_p95))
    md.append("")
    md.append("## Notas")
    md.append("")
    md.append("- Esses sinais sao proxies de regime/congestao; nao tentam prever candle.")
    md.append("- Para ficar util intraday: coletar por varios dias/horarios e cruzar com vol/range da SOL no perp.")

    with open(args.out_md, "w") as f:
        f.write("\n".join(md).rstrip() + "\n")
    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

