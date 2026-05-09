#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, cwd=str(ROOT))
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


def _latest(pattern_dir: Path, prefix: str) -> Path:
    matches = sorted(pattern_dir.glob(prefix))
    if not matches:
        raise FileNotFoundError(f"No files matching {prefix} in {pattern_dir}")
    return matches[-1]


def main() -> int:
    p = argparse.ArgumentParser(description="Collect a SOL full-stack research bundle and build the aligned dataset.")
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--duration", type=int, default=600, help="Seconds of orderflow collection.")
    p.add_argument("--poll", type=float, default=1.0)
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--out-dir", default=str(ROOT / "studies" / "2026-04-28__sol_ai_stack" / "artifacts"))
    p.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification for public API download.")
    args = p.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    insecure_args = ["--insecure"] if args.insecure else []

    # 1. Collect the live orderflow window aligned to the current period.
    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "collect" / "bybit_collect_orderflow.py"),
            "--symbol",
            args.symbol,
            "--duration",
            str(args.duration),
            "--poll",
            str(args.poll),
            "--out-dir",
            str(out_dir),
            *insecure_args,
        ]
    )

    trades_csv = _latest(out_dir, f"trades_{args.symbol}_*.csv")
    orderbook_csv = _latest(out_dir, f"orderbook_{args.symbol}_*.csv")

    # 2. Download aligned market context.
    downloads = [
        (
            ROOT / "scripts" / "download" / "bybit_download_kline.py",
            ["--symbol", "SOLUSDT", "--interval", "5", "--days", str(args.days), "--out", str(out_dir / "bybit_kline_SOLUSDT_5m_30d_live.csv")],
        ),
        (
            ROOT / "scripts" / "download" / "bybit_download_kline.py",
            ["--symbol", "BTCUSDT", "--interval", "5", "--days", str(args.days), "--out", str(out_dir / "bybit_kline_BTCUSDT_5m_30d_live.csv")],
        ),
        (
            ROOT / "scripts" / "download" / "bybit_download_kline.py",
            ["--symbol", "ETHUSDT", "--interval", "5", "--days", str(args.days), "--out", str(out_dir / "bybit_kline_ETHUSDT_5m_30d_live.csv")],
        ),
        (
            ROOT / "scripts" / "download" / "bybit_download_funding.py",
            ["--symbol", "SOLUSDT", "--days", "60", "--out", str(out_dir / "bybit_funding_SOLUSDT_60d_live.csv")],
        ),
        (
            ROOT / "scripts" / "download" / "bybit_download_open_interest.py",
            ["--symbol", "SOLUSDT", "--interval-time", "5min", "--days", str(args.days), "--out", str(out_dir / "bybit_open_interest_SOLUSDT_5m_30d_live.csv")],
        ),
    ]
    for script, extra in downloads:
        _run([sys.executable, str(script), *extra, *insecure_args])

    dataset_csv = out_dir / "sol_ai_dataset_fullstack_live.csv"
    report_md = out_dir / "report_fullstack_live.md"
    live_tail_csv = out_dir / "sol_ai_live_tail.csv"
    live_tail_report = out_dir / "report_live_tail.md"
    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build" / "build_sol_ai_dataset.py"),
            "--kline-csv",
            str(out_dir / "bybit_kline_SOLUSDT_5m_30d_live.csv"),
            "--btc-kline-csv",
            str(out_dir / "bybit_kline_BTCUSDT_5m_30d_live.csv"),
            "--eth-kline-csv",
            str(out_dir / "bybit_kline_ETHUSDT_5m_30d_live.csv"),
            "--funding-csv",
            str(out_dir / "bybit_funding_SOLUSDT_60d_live.csv"),
            "--open-interest-csv",
            str(out_dir / "bybit_open_interest_SOLUSDT_5m_30d_live.csv"),
            "--trades-csv",
            str(trades_csv),
            "--orderbook-csv",
            str(orderbook_csv),
            "--dataset-csv",
            str(dataset_csv),
            "--report-md",
            str(report_md),
        ]
    )
    _run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build" / "build_sol_live_tail_dataset.py"),
            "--kline-csv",
            str(out_dir / "bybit_kline_SOLUSDT_5m_30d_live.csv"),
            "--btc-kline-csv",
            str(out_dir / "bybit_kline_BTCUSDT_5m_30d_live.csv"),
            "--eth-kline-csv",
            str(out_dir / "bybit_kline_ETHUSDT_5m_30d_live.csv"),
            "--funding-csv",
            str(out_dir / "bybit_funding_SOLUSDT_60d_live.csv"),
            "--open-interest-csv",
            str(out_dir / "bybit_open_interest_SOLUSDT_5m_30d_live.csv"),
            "--trades-csv",
            str(trades_csv),
            "--orderbook-csv",
            str(orderbook_csv),
            "--dataset-csv",
            str(live_tail_csv),
            "--report-md",
            str(live_tail_report),
        ]
    )

    tag = datetime.now(tz=timezone.utc).isoformat()
    bundle_report = out_dir / "collection_bundle_report.md"
    with open(bundle_report, "w") as f:
        f.write("# SOL Full-Stack Collection Bundle\n\n")
        f.write(f"- Generated at: `{tag}`\n")
        f.write(f"- Trades CSV: `{trades_csv}`\n")
        f.write(f"- Orderbook CSV: `{orderbook_csv}`\n")
        f.write(f"- Dataset CSV: `{dataset_csv}`\n")
        f.write(f"- Dataset report: `{report_md}`\n")
        f.write(f"- Live tail CSV: `{live_tail_csv}`\n")
        f.write(f"- Live tail report: `{live_tail_report}`\n")
        f.write("\n## Notes\n\n")
        f.write("- This bundle is the minimum aligned input needed to test microstructure coverage in the SOL dataset.\n")
        f.write("- Coverage will still be sparse if the orderflow collection window is short relative to the kline history.\n")

    print(str(dataset_csv))
    print(str(report_md))
    print(str(live_tail_csv))
    print(str(live_tail_report))
    print(str(bundle_report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
