#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _interval_label(interval: str) -> str:
    mapping = {
        "1": "1m",
        "3": "3m",
        "5": "5m",
        "15": "15m",
        "30": "30m",
        "60": "1h",
        "120": "2h",
        "240": "4h",
        "360": "6h",
        "720": "12h",
        "D": "1d",
        "W": "1w",
        "M": "1mo",
    }
    return mapping.get(interval, interval)


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, cwd=str(ROOT))
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


def main() -> int:
    p = argparse.ArgumentParser(
        description="Download Bybit research klines for many symbols and intervals."
    )
    p.add_argument(
        "--symbols",
        nargs="+",
        default=["SOLUSDT", "BTCUSDT", "ETHUSDT", "XRPUSDT", "AVAXUSDT"],
    )
    p.add_argument("--intervals", nargs="+", default=["1", "5", "15"])
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--category", default="linear", choices=["linear", "spot", "inverse"])
    p.add_argument(
        "--out-root",
        default=str(ROOT / "data" / "raw" / "bybit" / "klines"),
        help="Root output directory; files are stored as <out-root>/<symbol>/<interval-label>/<file>.csv",
    )
    p.add_argument("--base-url", default="https://api.bybit.com")
    p.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification.")
    args = p.parse_args()

    script = ROOT / "scripts" / "download" / "bybit_download_kline.py"
    insecure_args = ["--insecure"] if args.insecure else []

    for symbol in args.symbols:
        for interval in args.intervals:
            label = _interval_label(interval)
            interval_dir = Path(args.out_root) / symbol / label
            interval_dir.mkdir(parents=True, exist_ok=True)
            out = interval_dir / f"bybit_kline_{symbol}_{label}_{args.days}d.csv"
            _run(
                [
                    sys.executable,
                    str(script),
                    "--symbol",
                    symbol,
                    "--category",
                    args.category,
                    "--interval",
                    interval,
                    "--days",
                    str(args.days),
                    "--out",
                    str(out),
                    "--base-url",
                    args.base_url,
                    *insecure_args,
                ]
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
