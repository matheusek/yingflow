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
    c: float


@dataclass(frozen=True)
class EventRow:
    side: str
    vol_regime: str
    context: str
    ret_fwd_1_bps: float
    ret_fwd_3_bps: float
    ret_fwd_12_bps: float


def _load_close_bars(path: str) -> list[Bar]:
    bars: list[Bar] = []
    with open(path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            bars.append(Bar(ts=datetime.fromisoformat(row["timestamp_utc"]), c=float(row["close"])))
    bars.sort(key=lambda x: x.ts)
    return bars


def _logret_bps(a: float, b: float) -> float:
    return math.log(b / a) * 10_000.0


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


def _mean(vals: list[float]) -> float:
    return sum(vals) / len(vals) if vals else float("nan")


def _fmt(x: float, nd: int = 2) -> str:
    if x != x:
        return "nan"
    return f"{x:.{nd}f}"


def _rolling_abs_mean(rets: list[float], end_idx: int, window: int) -> float:
    vals = [abs(x) for x in rets[end_idx - window + 1 : end_idx + 1]]
    return sum(vals) / len(vals)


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


def _signed_continuation(row: EventRow, horizon: int) -> float:
    raw = {
        1: row.ret_fwd_1_bps,
        3: row.ret_fwd_3_bps,
        12: row.ret_fwd_12_bps,
    }[horizon]
    return raw if row.side == "bull" else -raw


def _render_section(lines: list[str], title: str, rows: list[EventRow], horizon: int) -> None:
    lines.append(f"## {title}")
    lines.append("")
    lines.append("| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |")
    lines.append("|---|---:|---:|---:|---:|")
    for bucket, bucket_rows in rows:
        cont_vals = [_signed_continuation(r, horizon) for r in bucket_rows]
        cont_rate = sum(1 for x in cont_vals if x > 0) / len(cont_vals) if cont_vals else float("nan")
        avg_cont = _mean(cont_vals)
        avg_rev = _mean([-x for x in cont_vals])
        lines.append(
            f"| {bucket} | {len(bucket_rows)} | {_fmt(avg_cont)} | {_fmt(cont_rate,3)} | {_fmt(avg_rev)} |"
        )
    lines.append("")


def main() -> int:
    p = argparse.ArgumentParser(
        description="Study SOL continuation vs reversal conditioned by local volatility and 1h/4h context."
    )
    p.add_argument("--kline-5m", required=True)
    p.add_argument("--kline-1h", required=True)
    p.add_argument("--kline-4h", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    bars_5m = _load_close_bars(args.kline_5m)
    bars_1h = _load_close_bars(args.kline_1h)
    bars_4h = _load_close_bars(args.kline_4h)

    rets_5m = [_logret_bps(a.c, b.c) for a, b in zip(bars_5m, bars_5m[1:])]
    abs_rets = [abs(x) for x in rets_5m]
    impulse_threshold = _quantile(abs_rets, 0.90)

    ts_1h, sig_1h = _build_context_map(bars_1h, lookback=12)
    ts_4h, sig_4h = _build_context_map(bars_4h, lookback=6)

    vol_values: list[float] = []
    for i in range(11, len(rets_5m)):
        vol_values.append(_rolling_abs_mean(rets_5m, i, 12))
    vol_q1 = _quantile(vol_values, 1 / 3)
    vol_q2 = _quantile(vol_values, 2 / 3)

    events: list[EventRow] = []
    for i in range(11, len(rets_5m) - 12):
        cur_ret = rets_5m[i]
        if abs(cur_ret) < impulse_threshold:
            continue
        side = "bull" if cur_ret > 0 else "bear"
        vol = _rolling_abs_mean(rets_5m, i, 12)
        context = _context_label(
            _latest_signal(ts_1h, sig_1h, bars_5m[i + 1].ts),
            _latest_signal(ts_4h, sig_4h, bars_5m[i + 1].ts),
        )
        events.append(
            EventRow(
                side=side,
                vol_regime=_vol_label(vol, vol_q1, vol_q2),
                context=context,
                ret_fwd_1_bps=_logret_bps(bars_5m[i + 1].c, bars_5m[i + 2].c),
                ret_fwd_3_bps=_logret_bps(bars_5m[i + 1].c, bars_5m[i + 4].c),
                ret_fwd_12_bps=_logret_bps(bars_5m[i + 1].c, bars_5m[i + 13].c),
            )
        )

    grouped_side: dict[str, list[EventRow]] = defaultdict(list)
    grouped_context: dict[str, list[EventRow]] = defaultdict(list)
    grouped_combo: dict[str, list[EventRow]] = defaultdict(list)
    for row in events:
        grouped_side[row.side].append(row)
        grouped_context[f"{row.side} / {row.context} / {row.vol_regime}"].append(row)
        grouped_combo[f"{row.side} / {row.context}"].append(row)

    min_events_rank = 20
    filtered_context = {k: v for k, v in grouped_context.items() if len(v) >= min_events_rank}
    ranked_h3 = sorted(filtered_context.items(), key=lambda kv: _mean([_signed_continuation(r, 3) for r in kv[1]]), reverse=True)
    ranked_h12 = sorted(filtered_context.items(), key=lambda kv: _mean([_signed_continuation(r, 12) for r in kv[1]]), reverse=True)

    lines: list[str] = []
    lines.append("# SOL Continuation vs Reversal by Regime")
    lines.append("")
    lines.append("- base timeframe: `5m`")
    lines.append("- context timeframe: `1h` trailing 12h return + `4h` trailing 24h return")
    lines.append(f"- impulse threshold: top `10%` of `|5m return|` => `{_fmt(impulse_threshold,2)}` bps")
    lines.append(f"- vol regime cutoffs: low<=`{_fmt(vol_q1,2)}` mid<=`{_fmt(vol_q2,2)}` high>`{_fmt(vol_q2,2)}`")
    lines.append(f"- events analyzed: `{len(events)}`")
    lines.append("")

    _render_section(lines, "Baseline H+1", sorted(grouped_side.items()), 1)
    _render_section(lines, "Baseline H+3", sorted(grouped_side.items()), 3)
    _render_section(lines, "Baseline H+12", sorted(grouped_side.items()), 12)
    _render_section(lines, "By Direction Context H+3", sorted(grouped_combo.items()), 3)
    _render_section(lines, "By Direction Context H+12", sorted(grouped_combo.items()), 12)
    lines.append(f"- buckets ranqueados exigem no mínimo `{min_events_rank}` eventos")
    lines.append("")
    _render_section(lines, "Best/Worst Buckets H+3", ranked_h3[:6] + ranked_h3[-6:], 3)
    _render_section(lines, "Best/Worst Buckets H+12", ranked_h12[:6] + ranked_h12[-6:], 12)

    lines.append("## Interpretation")
    lines.append("")
    if ranked_h3:
        best_h3 = ranked_h3[0]
        worst_h3 = ranked_h3[-1]
        lines.append(f"- melhor bucket em `H+3`: `{best_h3[0]}` com `{_fmt(_mean([_signed_continuation(r, 3) for r in best_h3[1]]))}` bps por evento.")
        lines.append(f"- pior bucket em `H+3`: `{worst_h3[0]}` com `{_fmt(_mean([_signed_continuation(r, 3) for r in worst_h3[1]]))}` bps por evento.")
    if ranked_h12:
        best_h12 = ranked_h12[0]
        worst_h12 = ranked_h12[-1]
        lines.append(f"- melhor bucket em `H+12`: `{best_h12[0]}` com `{_fmt(_mean([_signed_continuation(r, 12) for r in best_h12[1]]))}` bps por evento.")
        lines.append(f"- pior bucket em `H+12`: `{worst_h12[0]}` com `{_fmt(_mean([_signed_continuation(r, 12) for r in worst_h12[1]]))}` bps por evento.")
    lines.append("- continuação positiva significa que seguir a direção do impulso ganhou dinheiro em média.")
    lines.append("- valor negativo significa que a leitura correta teria sido reversão, não continuação.")

    with open(args.out_md, "w") as f:
        f.write("\n".join(lines).rstrip() + "\n")

    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
