#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import os
import sys
from datetime import datetime

# Allow running without installing the package.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.system.config import MVPConfig  # noqa: E402
from yingflow.system.sim import run_mvp_backtest, write_trades_csv  # noqa: E402
from yingflow.system.types import Candle  # noqa: E402


def load_kline_csv(path: str) -> list[Candle]:
    candles: list[Candle] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            ts = datetime.fromisoformat(row["timestamp_utc"])
            candles.append(
                Candle(
                    ts=ts,
                    o=float(row["open"]),
                    h=float(row["high"]),
                    l=float(row["low"]),
                    c=float(row["close"]),
                    v=float(row.get("volume", "0") or "0"),
                    turnover=float(row.get("turnover", "0") or "0"),
                )
            )
    candles.sort(key=lambda x: x.ts)
    return candles


def main() -> int:
    p = argparse.ArgumentParser(description="Run MVP backtest for SOLUSDT on a Bybit kline CSV.")
    p.add_argument("--kline-csv", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--notional", type=float, default=2000.0)
    p.add_argument("--taker-fee", type=float, default=0.00055)
    p.add_argument("--spread-bps", type=float, default=1.17)
    args = p.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    cfg = MVPConfig(
        notional_usd=args.notional,
        taker_fee_rate=args.taker_fee,
        spread_bps=args.spread_bps,
    )

    candles = load_kline_csv(args.kline_csv)
    trades, summary, extras = run_mvp_backtest(candles, cfg)

    trades_csv = os.path.join(args.out_dir, "trades.csv")
    write_trades_csv(trades, trades_csv)

    report = os.path.join(args.out_dir, "report.txt")
    with open(report, "w") as f:
        f.write(f"symbol={cfg.symbol} interval={cfg.interval}\n")
        f.write(f"bars={len(candles)} trades={summary.trades}\n")
        f.write(f"net_pnl_usd={summary.net_pnl:.4f}\n")
        f.write(f"win_rate={summary.win_rate:.4f} profit_factor={summary.profit_factor:.4f}\n")
        f.write(f"avg_win={summary.avg_win:.4f} avg_loss={summary.avg_loss:.4f}\n")
        f.write(f"expectancy={summary.expectancy:.4f} max_drawdown_usd={summary.max_drawdown:.4f}\n")
        f.write("diagnostics:\n")
        for k, v in extras["diagnostics"].items():
            f.write(f"  {k}: {v}\n")
        f.write("monthly_pnl_usd:\n")
        for k, v in extras["monthly_pnl"].items():
            f.write(f"  {k}: {v:.4f}\n")

    print(report)
    print(trades_csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
