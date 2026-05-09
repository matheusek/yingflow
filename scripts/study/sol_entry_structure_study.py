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


@dataclass(frozen=True)
class Candidate:
    idx: int
    vol_regime: str
    context: str
    impulse_bps: float
    hour: int
    session: str


@dataclass(frozen=True)
class VariantResult:
    name: str
    events: int
    avg_h3: float
    avg_h6: float
    avg_h12: float
    avg_mfe12: float
    avg_mae12: float
    win_h12: float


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


def _collect_candidates(k5: list[Bar], k1h: list[Bar], k4h: list[Bar]) -> tuple[list[Candidate], float]:
    rets_5m = [_logret_bps(a.c, b.c) for a, b in zip(k5, k5[1:])]
    abs_rets = [abs(x) for x in rets_5m]
    impulse_threshold = _quantile(abs_rets, 0.90)
    vol_values = [_rolling_abs_mean(rets_5m, i, 12) for i in range(11, len(rets_5m))]
    vol_q1 = _quantile(vol_values, 1 / 3)
    vol_q2 = _quantile(vol_values, 2 / 3)

    ts_1h, sig_1h = _build_context_map(k1h, 12)
    ts_4h, sig_4h = _build_context_map(k4h, 6)

    out: list[Candidate] = []
    for i in range(11, len(rets_5m) - 14):
        cur_ret = rets_5m[i]
        if cur_ret < impulse_threshold:
            continue
        context = _context_label(
            _latest_signal(ts_1h, sig_1h, k5[i + 1].ts),
            _latest_signal(ts_4h, sig_4h, k5[i + 1].ts),
        )
        vol = _rolling_abs_mean(rets_5m, i, 12)
        vol_regime = _vol_label(vol, vol_q1, vol_q2)
        if context != "aligned_up" or vol_regime != "high":
            continue
        out.append(
            Candidate(
                idx=i,
                vol_regime=vol_regime,
                context=context,
                impulse_bps=cur_ret,
                hour=k5[i + 1].ts.hour,
                session=_session_name(k5[i + 1].ts.hour),
            )
        )
    return out, impulse_threshold


def _evaluate_variant(name: str, k5: list[Bar], candidates: list[Candidate], entry_selector) -> VariantResult:
    h3_vals: list[float] = []
    h6_vals: list[float] = []
    h12_vals: list[float] = []
    mfe_vals: list[float] = []
    mae_vals: list[float] = []

    for c in candidates:
        entry_idx = entry_selector(c, k5)
        if entry_idx is None or entry_idx + 12 >= len(k5):
            continue
        entry = k5[entry_idx].c
        future = k5[entry_idx : entry_idx + 13]
        h3_vals.append(_logret_bps(entry, future[3].c))
        h6_vals.append(_logret_bps(entry, future[6].c))
        h12_vals.append(_logret_bps(entry, future[12].c))
        mfe_vals.append(max(_logret_bps(entry, bar.h) for bar in future))
        mae_vals.append(min(_logret_bps(entry, bar.l) for bar in future))

    win = sum(1 for x in h12_vals if x > 0) / len(h12_vals) if h12_vals else float("nan")
    return VariantResult(
        name=name,
        events=len(h12_vals),
        avg_h3=_mean(h3_vals),
        avg_h6=_mean(h6_vals),
        avg_h12=_mean(h12_vals),
        avg_mfe12=_mean(mfe_vals),
        avg_mae12=_mean(mae_vals),
        win_h12=win,
    )


def main() -> int:
    p = argparse.ArgumentParser(description="Study entry structure inside SOL bull/aligned_up/high bucket.")
    p.add_argument("--kline-5m", required=True)
    p.add_argument("--kline-1h", required=True)
    p.add_argument("--kline-4h", required=True)
    p.add_argument("--out-md", required=True)
    args = p.parse_args()

    k5 = _load_kline(args.kline_5m)
    k1h = _load_kline(args.kline_1h)
    k4h = _load_kline(args.kline_4h)

    candidates, impulse_threshold = _collect_candidates(k5, k1h, k4h)
    impulse_q75 = _quantile([c.impulse_bps for c in candidates], 0.75)

    def immediate(c: Candidate, bars: list[Bar]) -> int | None:
        return c.idx + 1

    def delay_1(c: Candidate, bars: list[Bar]) -> int | None:
        return c.idx + 2

    def delay_2(c: Candidate, bars: list[Bar]) -> int | None:
        return c.idx + 3

    def one_bar_pullback(c: Candidate, bars: list[Bar]) -> int | None:
        next_bar = bars[c.idx + 2]
        entry_bar = bars[c.idx + 1]
        return c.idx + 2 if next_bar.c < entry_bar.c else None

    def no_extreme_impulse(c: Candidate, bars: list[Bar]) -> int | None:
        return c.idx + 1 if c.impulse_bps <= impulse_q75 else None

    variants = [
        _evaluate_variant("immediate_next_close", k5, candidates, immediate),
        _evaluate_variant("delay_1_bar", k5, candidates, delay_1),
        _evaluate_variant("delay_2_bars", k5, candidates, delay_2),
        _evaluate_variant("one_bar_pullback_only", k5, candidates, one_bar_pullback),
        _evaluate_variant("exclude_top_quartile_impulse", k5, candidates, no_extreme_impulse),
    ]

    session_groups: dict[str, list[Candidate]] = defaultdict(list)
    for c in candidates:
        session_groups[c.session].append(c)

    lines: list[str] = []
    lines.append("# SOL Entry Structure Study")
    lines.append("")
    lines.append("- target bucket: `bull / aligned_up / high`")
    lines.append(f"- impulse base threshold from full sample: `{_fmt(impulse_threshold)}` bps")
    lines.append(f"- target bucket events: `{len(candidates)}`")
    lines.append(f"- top quartile impulse cutoff inside bucket: `{_fmt(impulse_q75)}` bps")
    lines.append("")
    lines.append("## Entry Variants")
    lines.append("")
    lines.append("| variant | events | h3 | h6 | h12 | mfe12 | mae12 | win_h12 |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for v in variants:
        lines.append(
            f"| {v.name} | {v.events} | {_fmt(v.avg_h3)} | {_fmt(v.avg_h6)} | {_fmt(v.avg_h12)} | "
            f"{_fmt(v.avg_mfe12)} | {_fmt(v.avg_mae12)} | {_fmt(v.win_h12,3)} |"
        )
    lines.append("")
    lines.append("## Session Mix")
    lines.append("")
    for session in ["asia", "europe", "us", "transition"]:
        lines.append(f"- {session}: {len(session_groups.get(session, []))} eventos")
    lines.append("")

    best = max(variants, key=lambda x: (x.avg_h12 if x.avg_h12 == x.avg_h12 else -10**9))
    lines.append("## Interpretation")
    lines.append("")
    lines.append(
        f"- melhor variante bruta por `H+12`: `{best.name}` com `{_fmt(best.avg_h12)}` bps, `MFE12={_fmt(best.avg_mfe12)}` e `MAE12={_fmt(best.avg_mae12)}`."
    )
    lines.append("- se atrasar reduz `MAE` sem matar muito `H+12`, isso sugere que entrada imediata está pagando esticamento.")
    lines.append("- se filtro de impulso extremo melhora o perfil, então o problema é overextension e não a tese de continuação em si.")
    lines.append("- se pullback curto melhora pouco mas destrói amostra, ele talvez não sirva como regra base.")

    with open(args.out_md, "w") as f:
        f.write("\n".join(lines).rstrip() + "\n")

    print(args.out_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
