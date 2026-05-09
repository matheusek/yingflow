from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Tuple

from .types import Trade


@dataclass(frozen=True)
class Summary:
    trades: int
    win_rate: float
    profit_factor: float
    avg_win: float
    avg_loss: float
    expectancy: float
    net_pnl: float
    max_drawdown: float


def monthly_pnl(trades: Iterable[Trade]) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for t in trades:
        k = t.exit_ts.strftime("%Y-%m")
        out[k] = out.get(k, 0.0) + t.pnl_usd_net
    return dict(sorted(out.items()))


def equity_curve(trades: Iterable[Trade]) -> List[Tuple[datetime, float]]:
    eq = 0.0
    pts: List[Tuple[datetime, float]] = []
    for t in sorted(trades, key=lambda x: x.exit_ts):
        eq += t.pnl_usd_net
        pts.append((t.exit_ts, eq))
    return pts


def max_drawdown(equity: List[Tuple[datetime, float]]) -> float:
    peak = float("-inf")
    mdd = 0.0
    for _, eq in equity:
        if eq > peak:
            peak = eq
        dd = peak - eq
        if dd > mdd:
            mdd = dd
    return mdd


def summarize(trades: List[Trade]) -> Summary:
    n = len(trades)
    if n == 0:
        return Summary(
            trades=0,
            win_rate=0.0,
            profit_factor=0.0,
            avg_win=0.0,
            avg_loss=0.0,
            expectancy=0.0,
            net_pnl=0.0,
            max_drawdown=0.0,
        )

    wins = [t.pnl_usd_net for t in trades if t.pnl_usd_net > 0]
    losses = [-t.pnl_usd_net for t in trades if t.pnl_usd_net < 0]
    win_rate = len(wins) / n

    gross_win = sum(wins)
    gross_loss = sum(losses)
    pf = (gross_win / gross_loss) if gross_loss > 0 else float("inf")

    avg_win = (gross_win / len(wins)) if wins else 0.0
    avg_loss = (gross_loss / len(losses)) if losses else 0.0
    expectancy = sum(t.pnl_usd_net for t in trades) / n

    eq = equity_curve(trades)
    mdd = max_drawdown(eq)

    return Summary(
        trades=n,
        win_rate=win_rate,
        profit_factor=pf,
        avg_win=avg_win,
        avg_loss=avg_loss,
        expectancy=expectancy,
        net_pnl=sum(t.pnl_usd_net for t in trades),
        max_drawdown=mdd,
    )

