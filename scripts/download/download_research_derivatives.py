#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, cwd=str(ROOT))
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


def main() -> int:
    p = argparse.ArgumentParser(
        description="Download Bybit funding and open interest history for many symbols."
    )
    p.add_argument(
        "--symbols",
        nargs="+",
        default=["SOLUSDT", "BTCUSDT", "ETHUSDT", "XRPUSDT", "AVAXUSDT"],
    )
    p.add_argument("--funding-days", type=int, default=60)
    p.add_argument("--open-interest-days", type=int, default=30)
    p.add_argument("--open-interest-interval", default="5min")
    p.add_argument("--category", default="linear", choices=["linear", "inverse"])
    p.add_argument(
        "--out-root",
        default=str(ROOT / "data" / "raw" / "bybit"),
        help="Root output directory; writes to funding/<symbol>/ and open_interest/<symbol>/<interval>/",
    )
    p.add_argument("--base-url", default="https://api.bybit.com")
    p.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification.")
    args = p.parse_args()

    funding_script = ROOT / "scripts" / "download" / "bybit_download_funding.py"
    oi_script = ROOT / "scripts" / "download" / "bybit_download_open_interest.py"
    insecure_args = ["--insecure"] if args.insecure else []

    for symbol in args.symbols:
        funding_dir = Path(args.out_root) / "funding" / symbol
        funding_dir.mkdir(parents=True, exist_ok=True)
        funding_out = funding_dir / f"bybit_funding_{symbol}_{args.funding_days}d.csv"
        _run(
            [
                sys.executable,
                str(funding_script),
                "--symbol",
                symbol,
                "--category",
                args.category,
                "--days",
                str(args.funding_days),
                "--out",
                str(funding_out),
                "--base-url",
                args.base_url,
                *insecure_args,
            ]
        )

        oi_dir = Path(args.out_root) / "open_interest" / symbol / args.open_interest_interval
        oi_dir.mkdir(parents=True, exist_ok=True)
        oi_out = oi_dir / f"bybit_open_interest_{symbol}_{args.open_interest_interval}_{args.open_interest_days}d.csv"
        _run(
            [
                sys.executable,
                str(oi_script),
                "--symbol",
                symbol,
                "--category",
                args.category,
                "--interval-time",
                args.open_interest_interval,
                "--days",
                str(args.open_interest_days),
                "--out",
                str(oi_out),
                "--base-url",
                args.base_url,
                *insecure_args,
            ]
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
