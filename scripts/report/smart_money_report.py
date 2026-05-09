#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai.dataset import load_kline_csv  # noqa: E402
from yingflow.smart_money import smart_money_summary  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description="Summarize objective smart money proxies from kline candles.")
    p.add_argument("--kline-csv", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    candles = load_kline_csv(args.kline_csv)
    summary = smart_money_summary(candles)
    os.makedirs(os.path.dirname(args.out_md), exist_ok=True)
    with open(args.out_md, "w") as f:
        f.write("# SOL Smart Money Proxy Report\n\n")
        f.write(f"- Source: `{args.kline_csv}`\n")
        f.write(f"- Bars: `{len(candles)}`\n\n")
        f.write("## Event Counts\n\n")
        for key, value in summary.items():
            f.write(f"- {key}: `{int(value) if float(value).is_integer() else value:.0f}`\n" if key != "swing_points" else f"- {key}: `{int(value)}`\n")
        f.write("\n## Interpretation\n\n")
        f.write("- `smart money` aqui significa apenas proxy objetiva: sweep, displacement, FVG e BOS/CHOCH.\n")
        f.write("- Se esses eventos nao melhorarem o modelo junto com microestrutura, nao merecem ficar na stack.\n")
    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
