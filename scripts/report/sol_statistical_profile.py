#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Bar:
    ts: datetime
    o: float
    h: float
    l: float
    c: float
    v: float
    turnover: float


def _load_kline_csv(path: str) -> list[Bar]:
    bars: list[Bar] = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            bars.append(
                Bar(
                    ts=datetime.fromisoformat(row["timestamp_utc"]),
                    o=float(row["open"]),
                    h=float(row["high"]),
                    l=float(row["low"]),
                    c=float(row["close"]),
                    v=float(row.get("volume", "0") or "0"),
                    turnover=float(row.get("turnover", "0") or "0"),
                )
            )
    bars.sort(key=lambda x: x.ts)
    return bars


def _quantile(vals: list[float], q: float) -> float:
    if not vals:
        return float("nan")
    if len(vals) == 1:
        return vals[0]
    xs = sorted(vals)
    pos = (len(xs) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return xs[lo]
    frac = pos - lo
    return xs[lo] * (1.0 - frac) + xs[hi] * frac


def _mean(vals: list[float]) -> float:
    return statistics.fmean(vals) if vals else float("nan")


def _std(vals: list[float]) -> float:
    return statistics.pstdev(vals) if len(vals) >= 2 else float("nan")


def _fmt(x: float, nd: int = 4) -> str:
    if x != x:
        return "nan"
    return f"{x:.{nd}f}"


def _log_returns_bps(bars: list[Bar]) -> list[float]:
    out: list[float] = []
    for prev, cur in zip(bars, bars[1:]):
        if prev.c <= 0 or cur.c <= 0:
            continue
        out.append(math.log(cur.c / prev.c) * 10_000.0)
    return out


def _range_bps(bars: list[Bar]) -> list[float]:
    out: list[float] = []
    for bar in bars:
        mid = (bar.h + bar.l) / 2.0
        if mid <= 0:
            continue
        out.append(((bar.h - bar.l) / mid) * 10_000.0)
    return out


def _acf(vals: list[float], lag: int) -> float:
    if len(vals) < lag + 5:
        return float("nan")
    mean = _mean(vals)
    centered = [v - mean for v in vals]
    denom = sum(v * v for v in centered)
    if denom == 0:
        return 0.0
    numer = sum(centered[i] * centered[i + lag] for i in range(len(centered) - lag))
    return numer / denom


def _skew(vals: list[float]) -> float:
    if len(vals) < 3:
        return float("nan")
    mean = _mean(vals)
    std = _std(vals)
    if std == 0 or std != std:
        return 0.0
    return _mean([((x - mean) / std) ** 3 for x in vals])


def _kurtosis_excess(vals: list[float]) -> float:
    if len(vals) < 4:
        return float("nan")
    mean = _mean(vals)
    std = _std(vals)
    if std == 0 or std != std:
        return 0.0
    return _mean([((x - mean) / std) ** 4 for x in vals]) - 3.0


def _efficiency_ratio(closes: list[float]) -> float:
    if len(closes) < 2:
        return float("nan")
    net = abs(closes[-1] - closes[0])
    denom = sum(abs(b - a) for a, b in zip(closes, closes[1:]))
    if denom == 0:
        return 0.0
    return net / denom


def _session_name(hour_utc: int) -> str:
    if 0 <= hour_utc <= 7:
        return "asia"
    if 8 <= hour_utc <= 12:
        return "europe"
    if 13 <= hour_utc <= 21:
        return "us"
    return "transition"


def _bucket_key(label: str, ts: datetime) -> str:
    if label == "1d":
        iso_year, iso_week, _ = ts.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"
    return ts.date().isoformat()


def _timeframe_summary(label: str, bars: list[Bar]) -> list[str]:
    closes = [b.c for b in bars]
    rets = _log_returns_bps(bars)
    abs_rets = [abs(x) for x in rets]
    ranges = _range_bps(bars)

    by_hour_abs: dict[int, list[float]] = defaultdict(list)
    by_hour_rng: dict[int, list[float]] = defaultdict(list)
    by_session_abs: dict[str, list[float]] = defaultdict(list)
    by_bucket_er: dict[str, list[float]] = defaultdict(list)

    for idx, bar in enumerate(bars[1:], start=1):
        if idx - 1 < len(abs_rets):
            abs_ret = abs_rets[idx - 1]
            by_hour_abs[bar.ts.hour].append(abs_ret)
            by_session_abs[_session_name(bar.ts.hour)].append(abs_ret)
        if idx < len(ranges):
            by_hour_rng[bar.ts.hour].append(ranges[idx])

    grouped_by_bucket: dict[str, list[Bar]] = defaultdict(list)
    for bar in bars:
        grouped_by_bucket[_bucket_key(label, bar.ts)].append(bar)
    for bucket, bucket_bars in grouped_by_bucket.items():
        by_bucket_er[bucket].append(_efficiency_ratio([b.c for b in bucket_bars]))

    lines: list[str] = []
    lines.append(f"## {label}")
    lines.append("")
    lines.append(f"- período: `{bars[0].ts.isoformat()}` -> `{bars[-1].ts.isoformat()}`")
    lines.append(f"- barras: `{len(bars)}`")
    lines.append(
        f"- retorno log por barra: mean={_fmt(_mean(rets),4)} stdev={_fmt(_std(rets),4)} "
        f"skew={_fmt(_skew(rets),3)} ex_kurt={_fmt(_kurtosis_excess(rets),3)}"
    )
    lines.append(
        f"- quantis retorno: p01={_fmt(_quantile(rets,0.01),4)} p05={_fmt(_quantile(rets,0.05),4)} "
        f"p50={_fmt(_quantile(rets,0.50),4)} p95={_fmt(_quantile(rets,0.95),4)} p99={_fmt(_quantile(rets,0.99),4)}"
    )
    lines.append(
        f"- |ret| bps: mean={_fmt(_mean(abs_rets),4)} p95={_fmt(_quantile(abs_rets,0.95),4)} "
        f"p99={_fmt(_quantile(abs_rets,0.99),4)}"
    )
    lines.append(
        f"- range bps: mean={_fmt(_mean(ranges),3)} median={_fmt(_quantile(ranges,0.50),3)} "
        f"p95={_fmt(_quantile(ranges,0.95),3)} p99={_fmt(_quantile(ranges,0.99),3)}"
    )
    lines.append(
        f"- autocorr retorno: lag1={_fmt(_acf(rets,1),4)} lag2={_fmt(_acf(rets,2),4)} lag3={_fmt(_acf(rets,3),4)}"
    )
    lines.append(
        f"- autocorr |ret|: lag1={_fmt(_acf(abs_rets,1),4)} lag2={_fmt(_acf(abs_rets,2),4)} lag3={_fmt(_acf(abs_rets,3),4)}"
    )
    bucket_name = "semanal" if label == "1d" else "diário"
    bucket_ers = [vals[0] for vals in by_bucket_er.values()]
    lines.append(
        f"- efficiency ratio {bucket_name}: mean={_fmt(_mean(bucket_ers),3)} "
        f"p25={_fmt(_quantile(bucket_ers,0.25),3)} "
        f"p75={_fmt(_quantile(bucket_ers,0.75),3)}"
    )
    lines.append("")

    if label in {"1m", "5m", "15m", "1h", "4h"}:
        lines.append("Perfil por sessão UTC (`|ret|` médio em bps):")
        lines.append("")
        for session in ["asia", "europe", "us", "transition"]:
            lines.append(f"- {session}: {_fmt(_mean(by_session_abs.get(session, [])),4)}")
        lines.append("")

    if label in {"1m", "5m", "15m", "1h"}:
        top_hours = sorted(
            ((hr, _mean(vals)) for hr, vals in by_hour_abs.items() if vals),
            key=lambda x: x[1],
            reverse=True,
        )[:5]
        quiet_hours = sorted(
            ((hr, _mean(vals)) for hr, vals in by_hour_abs.items() if vals),
            key=lambda x: x[1],
        )[:5]
        lines.append("Horas UTC mais voláteis por `|ret|` médio:")
        lines.append("")
        for hr, val in top_hours:
            lines.append(f"- {hr:02d}:00 -> {_fmt(val,4)} bps")
        lines.append("")
        lines.append("Horas UTC mais calmas por `|ret|` médio:")
        lines.append("")
        for hr, val in quiet_hours:
            lines.append(f"- {hr:02d}:00 -> {_fmt(val,4)} bps")
        lines.append("")

    extremes = sorted(
        ((bars[i + 1].ts.isoformat(), rets[i]) for i in range(len(rets))),
        key=lambda x: x[1],
    )
    worst = extremes[:3]
    best = list(reversed(extremes[-3:]))
    lines.append("Extremos do período:")
    lines.append("")
    for ts, val in worst:
        lines.append(f"- pior: `{ts}` -> {_fmt(val,4)} bps")
    for ts, val in best:
        lines.append(f"- melhor: `{ts}` -> {_fmt(val,4)} bps")
    lines.append("")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a multi-timeframe statistical profile report for SOLUSDT.")
    parser.add_argument("--symbol", default="SOLUSDT")
    parser.add_argument("--kline-1m", required=True)
    parser.add_argument("--kline-5m", required=True)
    parser.add_argument("--kline-15m", required=True)
    parser.add_argument("--kline-1h", required=True)
    parser.add_argument("--kline-4h", required=True)
    parser.add_argument("--kline-1d", required=True)
    parser.add_argument("--out-md", required=True)
    args = parser.parse_args()

    bars_by_tf = {
        "1m": _load_kline_csv(args.kline_1m),
        "5m": _load_kline_csv(args.kline_5m),
        "15m": _load_kline_csv(args.kline_15m),
        "1h": _load_kline_csv(args.kline_1h),
        "4h": _load_kline_csv(args.kline_4h),
        "1d": _load_kline_csv(args.kline_1d),
    }

    for tf, bars in bars_by_tf.items():
        if len(bars) < 20:
            raise SystemExit(f"Not enough bars for {tf}.")

    lines: list[str] = []
    lines.append(f"# {args.symbol} Statistical Profile")
    lines.append("")
    lines.append("Objetivo: medir o comportamento estatístico da `SOL` em múltiplos timeframes, separando leitura tática de leitura de regime.")
    lines.append("")
    lines.append("## Interpretação Rápida")
    lines.append("")
    lines.append("- `1m`, `5m`, `15m`: execução, ruído, micro-movimento e janelas táticas.")
    lines.append("- `1h`, `4h`: persistência, regime e contexto direcional.")
    lines.append("- `1d`: estrutura ampla, assimetria e ambiente de mercado.")
    lines.append("")

    for tf in ["1m", "5m", "15m", "1h", "4h", "1d"]:
        lines.extend(_timeframe_summary(tf, bars_by_tf[tf]))

    lines.append("## Takeaways Operacionais")
    lines.append("")
    lines.append("- este relatório não mede edge; ele mede o terreno onde o edge teria que existir")
    lines.append("- a próxima camada correta é condicionar continuação/reversão por regime de volatilidade e por contexto de `1h` e `4h`")
    lines.append("- timeframes baixos devem ser lidos sempre à luz dos timeframes maiores, não isoladamente")

    with open(args.out_md, "w") as f:
        f.write("\n".join(lines).rstrip() + "\n")

    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
