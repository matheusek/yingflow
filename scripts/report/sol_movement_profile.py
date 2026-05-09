#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Tuple

import numpy as np


@dataclass(frozen=True)
class Bar:
    ts: datetime
    o: float
    h: float
    l: float
    c: float
    v: float
    t: float  # turnover


def _pct(vals: np.ndarray, p: float) -> float:
    if vals.size == 0:
        return float("nan")
    return float(np.quantile(vals, p))


def _fmt(x: float, nd: int = 4) -> str:
    if math.isnan(x):
        return "nan"
    return f"{x:.{nd}f}"


def _load_kline_csv(path: str) -> List[Bar]:
    bars: List[Bar] = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            ts = datetime.fromisoformat(row["timestamp_utc"])
            bars.append(
                Bar(
                    ts=ts,
                    o=float(row["open"]),
                    h=float(row["high"]),
                    l=float(row["low"]),
                    c=float(row["close"]),
                    v=float(row.get("volume", "0") or "0"),
                    t=float(row.get("turnover", "0") or "0"),
                )
            )
    bars.sort(key=lambda b: b.ts)
    return bars


def _logret_bps(c: np.ndarray) -> np.ndarray:
    # log return in bps
    prev = c[:-1]
    cur = c[1:]
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.log(cur / prev) * 10_000.0
    return r


def _range_bps(h: np.ndarray, l: np.ndarray) -> np.ndarray:
    mid = (h + l) / 2.0
    rng = np.maximum(0.0, h - l)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (rng / mid) * 10_000.0


def _acf(x: np.ndarray, max_lag: int) -> List[float]:
    x = x[~np.isnan(x)]
    if x.size < max_lag + 5:
        return [float("nan")] * max_lag
    x = x - x.mean()
    denom = float(np.dot(x, x))
    if denom == 0:
        return [0.0] * max_lag
    out = []
    for lag in range(1, max_lag + 1):
        out.append(float(np.dot(x[:-lag], x[lag:]) / denom))
    return out


def _kaufman_er(closes: np.ndarray) -> float:
    # Efficiency Ratio: abs(net change) / sum(abs changes). Range [0,1].
    if closes.size < 2:
        return float("nan")
    net = abs(float(closes[-1] - closes[0]))
    denom = float(np.sum(np.abs(np.diff(closes))))
    return net / denom if denom > 0 else 0.0


def _render_report(
    *,
    symbol: str,
    interval: str,
    bars: List[Bar],
    out_md: str,
) -> None:
    ts0 = bars[0].ts.isoformat()
    ts1 = bars[-1].ts.isoformat()

    o = np.array([b.o for b in bars], dtype=float)
    h = np.array([b.h for b in bars], dtype=float)
    l = np.array([b.l for b in bars], dtype=float)
    c = np.array([b.c for b in bars], dtype=float)
    v = np.array([b.v for b in bars], dtype=float)
    t = np.array([b.t for b in bars], dtype=float)

    ret_bps = _logret_bps(c)
    range_bps = _range_bps(h, l)

    abs_ret = np.abs(ret_bps)
    abs_ret_s = np.sort(abs_ret[~np.isnan(abs_ret)])
    worst = np.argsort(ret_bps)[:10]
    best = np.argsort(ret_bps)[-10:][::-1]

    acf1_5 = _acf(ret_bps, 5)
    acf_abs_1_5 = _acf(abs_ret, 5)

    # Daily grouping by UTC day.
    by_day: Dict[str, List[int]] = defaultdict(list)
    for i, b in enumerate(bars):
        day = b.ts.date().isoformat()
        by_day[day].append(i)

    days = sorted(by_day.keys())
    day_er: List[float] = []
    day_rv_bps: List[float] = []
    day_range_bps: List[float] = []
    for d in days:
        idx = by_day[d]
        closes = c[idx]
        er = _kaufman_er(closes)
        day_er.append(er)

        # realized vol per day via sqrt(sum r^2) in bps; use close-to-close log returns.
        if len(idx) >= 2:
            rr = _logret_bps(closes)
            rr = rr[~np.isnan(rr)]
            rv = float(np.sqrt(np.sum(rr * rr)))
        else:
            rv = float("nan")
        day_rv_bps.append(rv)

        rb = range_bps[idx]
        day_range_bps.append(float(np.nanmean(rb)))

    day_er_a = np.array(day_er, dtype=float)
    day_rv_a = np.array(day_rv_bps, dtype=float)
    day_rng_a = np.array(day_range_bps, dtype=float)

    # Intraday hour-of-day profile (UTC).
    by_hour_ret_abs: Dict[int, List[float]] = defaultdict(list)
    by_hour_range: Dict[int, List[float]] = defaultdict(list)
    for i, b in enumerate(bars[1:], start=1):
        hr = b.ts.hour
        if not math.isnan(abs_ret[i - 1]):
            by_hour_ret_abs[hr].append(float(abs_ret[i - 1]))
        if not math.isnan(range_bps[i]):
            by_hour_range[hr].append(float(range_bps[i]))

    def hour_table(dct: Dict[int, List[float]]) -> List[Tuple[int, float]]:
        out = []
        for hr in range(24):
            vals = np.array(dct.get(hr, []), dtype=float)
            out.append((hr, float(np.nanmean(vals)) if vals.size else float("nan")))
        return out

    hour_absret = hour_table(by_hour_ret_abs)
    hour_range = hour_table(by_hour_range)

    md = []
    md.append(f"# Study 002: {symbol} Movement Profile ({interval})")
    md.append("")
    md.append(f"Período: `{ts0}` -> `{ts1}`")
    md.append(f"Barras: `{len(bars)}`")
    md.append("")
    md.append("## Retornos (log, bps por barra)")
    md.append("")
    md.append(
        f"- mean={_fmt(float(np.nanmean(ret_bps)),4)} "
        f"stdev={_fmt(float(np.nanstd(ret_bps)),4)} "
        f"p01={_fmt(_pct(ret_bps,0.01),4)} p05={_fmt(_pct(ret_bps,0.05),4)} "
        f"p50={_fmt(_pct(ret_bps,0.50),4)} p95={_fmt(_pct(ret_bps,0.95),4)} p99={_fmt(_pct(ret_bps,0.99),4)}"
    )
    md.append(
        f"- |ret| mean={_fmt(float(np.nanmean(abs_ret)),4)} "
        f"p95={_fmt(_pct(abs_ret,0.95),4)} p99={_fmt(_pct(abs_ret,0.99),4)}"
    )
    md.append("")
    md.append("Autocorrelação (retornos):")
    md.append(f"- lag 1..5: {', '.join(_fmt(x,4) for x in acf1_5)}")
    md.append("Autocorrelação (|ret|, proxy de clustering de vol):")
    md.append(f"- lag 1..5: {', '.join(_fmt(x,4) for x in acf_abs_1_5)}")
    md.append("")
    md.append("## Range (high-low, bps por barra)")
    md.append("")
    md.append(
        f"- mean={_fmt(float(np.nanmean(range_bps)),3)} "
        f"median={_fmt(float(np.nanmedian(range_bps)),3)} "
        f"p95={_fmt(_pct(range_bps,0.95),3)} p99={_fmt(_pct(range_bps,0.99),3)}"
    )
    md.append("")
    md.append("## Regime Diário (UTC)")
    md.append("")
    md.append(
        f"- Efficiency Ratio (Kaufman ER) mean={_fmt(float(np.nanmean(day_er_a)),3)} "
        f"median={_fmt(float(np.nanmedian(day_er_a)),3)} p25={_fmt(_pct(day_er_a,0.25),3)} p75={_fmt(_pct(day_er_a,0.75),3)}"
    )
    md.append(
        f"- Realized vol (sqrt(sum r^2)) mean={_fmt(float(np.nanmean(day_rv_a)),2)} bps/dia "
        f"p95={_fmt(_pct(day_rv_a,0.95),2)}"
    )
    md.append(
        f"- Range médio por barra (média diária) mean={_fmt(float(np.nanmean(day_rng_a)),2)} bps"
    )
    md.append("")
    md.append("## Perfil Por Hora (UTC)")
    md.append("")
    md.append("Média de `|ret| bps` por hora:")
    md.append("")
    md.append("| hour | mean_abs_ret_bps |")
    md.append("|---:|---:|")
    for hr, val in hour_absret:
        md.append(f"| {hr:02d} | {_fmt(val,4)} |")
    md.append("")
    md.append("Média de `range bps` por hora:")
    md.append("")
    md.append("| hour | mean_range_bps |")
    md.append("|---:|---:|")
    for hr, val in hour_range:
        md.append(f"| {hr:02d} | {_fmt(val,3)} |")
    md.append("")
    md.append("## Barras Extremas (top 10)")
    md.append("")
    md.append("Piores retornos (bps):")
    md.append("")
    md.append("| ts_utc | ret_bps | range_bps |")
    md.append("|---|---:|---:|")
    for i in worst:
        md.append(
            f"| {bars[i+1].ts.isoformat()} | {_fmt(float(ret_bps[i]),4)} | {_fmt(float(range_bps[i+1]),3)} |"
        )
    md.append("")
    md.append("Melhores retornos (bps):")
    md.append("")
    md.append("| ts_utc | ret_bps | range_bps |")
    md.append("|---|---:|---:|")
    for i in best:
        md.append(
            f"| {bars[i+1].ts.isoformat()} | {_fmt(float(ret_bps[i]),4)} | {_fmt(float(range_bps[i+1]),3)} |"
        )
    md.append("")
    md.append("## Notas")
    md.append("")
    md.append("- Isso é **perfil estatístico**, não edge.")
    md.append("- Próximo passo natural: mapear regimes (trend vs chop) e medir custo/qualidade por regime.")

    with open(out_md, "w") as f:
        f.write("\n".join(md).rstrip() + "\n")


def main() -> int:
    p = argparse.ArgumentParser(description="Generate a SOL movement profile report from Bybit kline CSV.")
    p.add_argument("--symbol", default="SOLUSDT")
    p.add_argument("--interval", default="5m")
    p.add_argument("--kline-csv", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    bars = _load_kline_csv(args.kline_csv)
    if len(bars) < 10:
        raise SystemExit("Not enough bars.")
    _render_report(symbol=args.symbol, interval=args.interval, bars=bars, out_md=args.out_md)
    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

