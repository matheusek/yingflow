#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
from bisect import bisect_right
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
    turnover: float


@dataclass(frozen=True)
class OIRow:
    ts: datetime
    oi: float


@dataclass(frozen=True)
class Event:
    side: str
    vol_regime: str
    context: str
    hour: int
    session: str
    ret_h1: float
    ret_h3: float
    ret_h6: float
    ret_h12: float
    mae_h12: float
    mfe_h12: float


def _load_kline(path: str) -> list[Bar]:
    out: list[Bar] = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            out.append(
                Bar(
                    ts=datetime.fromisoformat(row["timestamp_utc"]),
                    o=float(row["open"]),
                    h=float(row["high"]),
                    l=float(row["low"]),
                    c=float(row["close"]),
                    turnover=float(row.get("turnover", "0") or "0"),
                )
            )
    out.sort(key=lambda x: x.ts)
    return out


def _load_oi(path: str) -> list[OIRow]:
    out: list[OIRow] = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            out.append(
                OIRow(
                    ts=datetime.fromisoformat(row["timestamp_utc"]),
                    oi=float(row["open_interest"]),
                )
            )
    out.sort(key=lambda x: x.ts)
    return out


def _logret_bps(a: float, b: float) -> float:
    return math.log(b / a) * 10_000.0


def _mean(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else float("nan")


def _quantile(vals: list[float], q: float) -> float:
    xs = sorted(vals)
    if not xs:
        return float("nan")
    if len(xs) == 1:
        return xs[0]
    pos = (len(xs) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return xs[lo]
    frac = pos - lo
    return xs[lo] * (1.0 - frac) + xs[hi] * frac


def _fmt(x: float, nd: int = 2) -> str:
    if x != x:
        return "nan"
    return f"{x:.{nd}f}"


def _session_name(hour_utc: int) -> str:
    if 0 <= hour_utc <= 7:
        return "asia"
    if 8 <= hour_utc <= 12:
        return "europe"
    if 13 <= hour_utc <= 21:
        return "us"
    return "transition"


def _build_context_map(bars: list[Bar], lookback: int) -> tuple[list[datetime], list[float]]:
    ts: list[datetime] = []
    signal: list[float] = []
    for i in range(lookback, len(bars)):
        ts.append(bars[i].ts)
        signal.append(_logret_bps(bars[i - lookback].c, bars[i].c))
    return ts, signal


def _latest_signal(ts_list: list[datetime], values: list[float], ts: datetime) -> float | None:
    idx = bisect_right(ts_list, ts) - 1
    if idx < 0:
        return None
    return values[idx]


def _context_label(sig_1h: float | None, sig_4h: float | None) -> str:
    if sig_1h is None or sig_4h is None:
        return "unknown"
    if sig_1h > 0 and sig_4h > 0:
        return "aligned_up"
    if sig_1h < 0 and sig_4h < 0:
        return "aligned_down"
    return "mixed"


def _vol_label(value: float, q1: float, q2: float) -> str:
    if value <= q1:
        return "low"
    if value <= q2:
        return "mid"
    return "high"


def _rolling_abs_mean(rets: list[float], end_idx: int, window: int) -> float:
    vals = [abs(x) for x in rets[end_idx - window + 1 : end_idx + 1]]
    return sum(vals) / len(vals)


def _signed_value(side: str, value: float) -> float:
    return value if side == "bull" else -value


def _build_events(k5: list[Bar], k1h: list[Bar], k4h: list[Bar]) -> tuple[list[Event], float, float, float]:
    rets_5m = [_logret_bps(a.c, b.c) for a, b in zip(k5, k5[1:])]
    abs_rets = [abs(x) for x in rets_5m]
    impulse_threshold = _quantile(abs_rets, 0.90)

    ts_1h, sig_1h = _build_context_map(k1h, 12)
    ts_4h, sig_4h = _build_context_map(k4h, 6)

    vol_values = [_rolling_abs_mean(rets_5m, i, 12) for i in range(11, len(rets_5m))]
    vol_q1 = _quantile(vol_values, 1 / 3)
    vol_q2 = _quantile(vol_values, 2 / 3)

    events: list[Event] = []
    for i in range(11, len(rets_5m) - 12):
        cur_ret = rets_5m[i]
        if abs(cur_ret) < impulse_threshold:
            continue
        side = "bull" if cur_ret > 0 else "bear"
        context = _context_label(
            _latest_signal(ts_1h, sig_1h, k5[i + 1].ts),
            _latest_signal(ts_4h, sig_4h, k5[i + 1].ts),
        )
        vol = _rolling_abs_mean(rets_5m, i, 12)
        entry = k5[i + 1].c
        future = k5[i + 1 : i + 13]
        fwd_close = {
            1: future[1].c,
            3: future[3].c,
            6: future[6].c,
            12: future[-1].c,
        }
        signed_path = []
        for bar in future:
            if side == "bull":
                mfe = _logret_bps(entry, bar.h)
                mae = _logret_bps(entry, bar.l)
            else:
                mfe = _logret_bps(bar.l, entry)
                mae = _logret_bps(bar.h, entry)
            signed_path.append((mfe, mae))
        events.append(
            Event(
                side=side,
                vol_regime=_vol_label(vol, vol_q1, vol_q2),
                context=context,
                hour=k5[i + 1].ts.hour,
                session=_session_name(k5[i + 1].ts.hour),
                ret_h1=_signed_value(side, _logret_bps(entry, fwd_close[1])),
                ret_h3=_signed_value(side, _logret_bps(entry, fwd_close[3])),
                ret_h6=_signed_value(side, _logret_bps(entry, fwd_close[6])),
                ret_h12=_signed_value(side, _logret_bps(entry, fwd_close[12])),
                mfe_h12=max(x[0] for x in signed_path),
                mae_h12=min(x[1] for x in signed_path),
            )
        )
    return events, impulse_threshold, vol_q1, vol_q2


def _bucket_name(e: Event) -> str:
    return f"{e.side} / {e.context} / {e.vol_regime}"


def _render_bucket_table(lines: list[str], title: str, rows: list[tuple[str, list[Event]]]) -> None:
    lines.append(f"## {title}")
    lines.append("")
    lines.append("| bucket | events | h1 | h3 | h6 | h12 | mfe12 | mae12 |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, evs in rows:
        lines.append(
            f"| {name} | {len(evs)} | {_fmt(_mean([e.ret_h1 for e in evs]))} | {_fmt(_mean([e.ret_h3 for e in evs]))} | "
            f"{_fmt(_mean([e.ret_h6 for e in evs]))} | {_fmt(_mean([e.ret_h12 for e in evs]))} | "
            f"{_fmt(_mean([e.mfe_h12 for e in evs]))} | {_fmt(_mean([e.mae_h12 for e in evs]))} |"
        )
    lines.append("")


def main() -> int:
    p = argparse.ArgumentParser(description="Pre-strategy diagnostics for SOL impulse buckets.")
    p.add_argument("--kline-1m", required=True)
    p.add_argument("--kline-5m", required=True)
    p.add_argument("--kline-1h", required=True)
    p.add_argument("--kline-4h", required=True)
    p.add_argument("--open-interest-5m", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    k1m = _load_kline(args.kline_1m)
    k5 = _load_kline(args.kline_5m)
    k1h = _load_kline(args.kline_1h)
    k4h = _load_kline(args.kline_4h)
    oi5 = _load_oi(args.open_interest_5m)

    events, impulse_threshold, vol_q1, vol_q2 = _build_events(k5, k1h, k4h)

    grouped: dict[str, list[Event]] = defaultdict(list)
    for e in events:
        grouped[_bucket_name(e)].append(e)
    min_events = 20
    ranked = [(k, v) for k, v in grouped.items() if len(v) >= min_events]
    ranked_h12 = sorted(ranked, key=lambda kv: _mean([e.ret_h12 for e in kv[1]]), reverse=True)

    session_groups: dict[str, list[Event]] = defaultdict(list)
    for e in events:
        session_groups[f"{e.side} / {e.context} / {e.session}"].append(e)
    ranked_sessions = sorted(
        [(k, v) for k, v in session_groups.items() if len(v) >= 20],
        key=lambda kv: _mean([e.ret_h12 for e in kv[1]]),
        reverse=True,
    )

    turnover_by_hour: dict[int, list[float]] = defaultdict(list)
    range_by_hour: dict[int, list[float]] = defaultdict(list)
    for bar in k1m:
        turnover_by_hour[bar.ts.hour].append(bar.turnover)
        mid = (bar.h + bar.l) / 2.0
        if mid > 0:
            range_by_hour[bar.ts.hour].append(((bar.h - bar.l) / mid) * 10_000.0)

    oi_change_by_hour: dict[int, list[float]] = defaultdict(list)
    for prev, cur in zip(oi5, oi5[1:]):
        if prev.oi > 0:
            oi_change_by_hour[cur.ts.hour].append(_logret_bps(prev.oi, cur.oi))

    hour_rows = []
    for hr in range(24):
        hour_rows.append(
            (
                hr,
                _mean(turnover_by_hour.get(hr, [])),
                _mean(range_by_hour.get(hr, [])),
                _mean(oi_change_by_hour.get(hr, [])),
            )
        )
    best_liquidity = sorted(hour_rows, key=lambda x: x[1], reverse=True)[:5]
    highest_range = sorted(hour_rows, key=lambda x: x[2], reverse=True)[:5]

    lines: list[str] = []
    lines.append("# SOL Pre-Strategy Diagnostics")
    lines.append("")
    lines.append("- objetivo: validar se os buckets estatísticos têm espaço operacional antes de virar regra")
    lines.append(f"- impulso base: top `10%` de `|5m return|` => `{_fmt(impulse_threshold)}` bps")
    lines.append(f"- vol local: `low <= {_fmt(vol_q1)}` / `mid <= {_fmt(vol_q2)}` / `high > {_fmt(vol_q2)}`")
    lines.append(f"- eventos totais: `{len(events)}`")
    lines.append(f"- buckets ranqueados: mínimo de `{min_events}` eventos")
    lines.append("")

    _render_bucket_table(lines, "Best Buckets by H+12", ranked_h12[:6])
    _render_bucket_table(lines, "Worst Buckets by H+12", list(reversed(ranked_h12[-6:])))
    _render_bucket_table(lines, "Hour/Session Splits by H+12", ranked_sessions[:6] + list(reversed(ranked_sessions[-6:])))

    lines.append("## Execution Proxy by Hour UTC")
    lines.append("")
    lines.append("Horas com maior turnover médio em `1m`:")
    lines.append("")
    for hr, turnover, rng, oi_chg in best_liquidity:
        lines.append(f"- {hr:02d}:00 -> turnover={_fmt(turnover,0)} range={_fmt(rng)}bps oi_delta={_fmt(oi_chg,2)}bps")
    lines.append("")
    lines.append("Horas com maior range médio em `1m`:")
    lines.append("")
    for hr, turnover, rng, oi_chg in highest_range:
        lines.append(f"- {hr:02d}:00 -> range={_fmt(rng)}bps turnover={_fmt(turnover,0)} oi_delta={_fmt(oi_chg,2)}bps")
    lines.append("")

    if ranked_h12:
        best = ranked_h12[0]
        worst = ranked_h12[-1]
        lines.append("## Interpretation")
        lines.append("")
        lines.append(
            f"- melhor bucket operacional bruto: `{best[0]}` com `H+12={_fmt(_mean([e.ret_h12 for e in best[1]]))}bps`, "
            f"`MFE12={_fmt(_mean([e.mfe_h12 for e in best[1]]))}bps`, `MAE12={_fmt(_mean([e.mae_h12 for e in best[1]]))}bps`."
        )
        lines.append(
            f"- pior bucket operacional bruto: `{worst[0]}` com `H+12={_fmt(_mean([e.ret_h12 for e in worst[1]]))}bps`, "
            f"`MFE12={_fmt(_mean([e.mfe_h12 for e in worst[1]]))}bps`, `MAE12={_fmt(_mean([e.mae_h12 for e in worst[1]]))}bps`."
        )
        lines.append("- buckets com `MFE` alto e `MAE` controlado merecem hipótese de continuação.")
        lines.append("- buckets com `H+12` negativo e `MAE` fundo tendem mais a hipótese de reversão ou veto de entrada.")

    with open(args.out_md, "w") as f:
        f.write("\n".join(lines).rstrip() + "\n")

    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
