from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


@dataclass(frozen=True)
class Candle:
    ts: datetime  # UTC
    o: float
    h: float
    l: float
    c: float
    v: float = 0.0
    turnover: float = 0.0


class Dir(str, Enum):
    LONG = "long"
    SHORT = "short"

    @property
    def sign(self) -> int:
        return 1 if self is Dir.LONG else -1


@dataclass
class Position:
    direction: Dir
    entry_ts: datetime
    entry_price: float
    qty_base: float  # base units
    stop_price: float
    take_profit_price: float
    max_exit_ts: datetime


@dataclass(frozen=True)
class Trade:
    direction: Dir
    entry_ts: datetime
    exit_ts: datetime
    entry_price: float
    exit_price: float
    qty_base: float
    pnl_usd_gross: float
    costs_usd: float
    pnl_usd_net: float
    exit_reason: str

