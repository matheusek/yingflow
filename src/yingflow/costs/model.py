from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable, Optional


class Side(str, Enum):
    LONG = "long"
    SHORT = "short"

    @property
    def sign(self) -> int:
        # Positive exposure for long, negative for short.
        return 1 if self is Side.LONG else -1


@dataclass(frozen=True)
class FeeSchedule:
    """
    Fee rates expressed as fractions, e.g. 0.00055 for 0.055%.
    """

    maker: float
    taker: float


@dataclass(frozen=True)
class SlippageModel:
    """
    Minimal slippage model for honest simulation.

    Start with a constant bps per side (calibrate later from orderbook).
    """

    bps_per_side: float = 0.0
    # Optional extra cost component based on spread bps; typical is ~half-spread for taker.
    include_half_spread: bool = True

    def estimate_bps(self, spread_bps: Optional[float]) -> float:
        half_spread = 0.0
        if self.include_half_spread and spread_bps is not None:
            half_spread = max(0.0, spread_bps) / 2.0
        return self.bps_per_side + half_spread


@dataclass(frozen=True)
class FundingPayment:
    """
    funding_rate is the rate applied to position notional (e.g. 0.0001 = 1 bp).
    timestamp is UTC when the funding is exchanged.
    """

    timestamp: datetime
    funding_rate: float


@dataclass(frozen=True)
class TradeFill:
    """
    Single fill summary for cost estimation.

    notional_usd: qty * price (for USDT linear perps)
    fee_rate: maker/taker fraction (e.g. 0.00055)
    slippage_bps: bps paid on this side (e.g. 2.0 means 0.02%)
    """

    notional_usd: float
    fee_rate: float
    slippage_bps: float = 0.0


@dataclass(frozen=True)
class TradeCosts:
    entry_fee_usd: float
    exit_fee_usd: float
    entry_slippage_usd: float
    exit_slippage_usd: float
    funding_usd: float

    @property
    def total_usd(self) -> float:
        return (
            self.entry_fee_usd
            + self.exit_fee_usd
            + self.entry_slippage_usd
            + self.exit_slippage_usd
            + self.funding_usd
        )


def _bps_to_frac(bps: float) -> float:
    return bps / 10_000.0


def estimate_trade_fill_cost_usd(fill: TradeFill) -> tuple[float, float]:
    fee_usd = fill.notional_usd * fill.fee_rate
    slip_usd = fill.notional_usd * _bps_to_frac(fill.slippage_bps)
    return fee_usd, slip_usd


def estimate_funding_cost_usd(
    *,
    side: Side,
    notional_usd: float,
    funding_events: Iterable[FundingPayment],
) -> float:
    """
    Funding cashflow sign convention:
    - If funding_rate > 0: longs pay shorts.
    - If funding_rate < 0: shorts pay longs.

    Returned value is a cost (positive means you pay, negative means you receive).
    """

    cost = 0.0
    for e in funding_events:
        if e.timestamp.tzinfo is None:
            raise ValueError("FundingPayment.timestamp must be timezone-aware (UTC).")
        # Long pays when rate is positive; short pays when rate is negative.
        cost += notional_usd * e.funding_rate * side.sign
    return cost


def estimate_round_trip_costs(
    *,
    side: Side,
    entry_notional_usd: float,
    exit_notional_usd: float,
    entry_fee_rate: float,
    exit_fee_rate: float,
    entry_spread_bps: Optional[float],
    exit_spread_bps: Optional[float],
    slippage: SlippageModel,
    funding_events: Iterable[FundingPayment] = (),
) -> TradeCosts:
    entry_fill = TradeFill(
        notional_usd=entry_notional_usd,
        fee_rate=entry_fee_rate,
        slippage_bps=slippage.estimate_bps(entry_spread_bps),
    )
    exit_fill = TradeFill(
        notional_usd=exit_notional_usd,
        fee_rate=exit_fee_rate,
        slippage_bps=slippage.estimate_bps(exit_spread_bps),
    )

    entry_fee, entry_slip = estimate_trade_fill_cost_usd(entry_fill)
    exit_fee, exit_slip = estimate_trade_fill_cost_usd(exit_fill)

    # Funding is exchanged only at discrete timestamps; pass only those you cross.
    # For perps, you can approximate with entry_notional_usd.
    funding_cost = estimate_funding_cost_usd(
        side=side, notional_usd=entry_notional_usd, funding_events=funding_events
    )

    return TradeCosts(
        entry_fee_usd=entry_fee,
        exit_fee_usd=exit_fee,
        entry_slippage_usd=entry_slip,
        exit_slippage_usd=exit_slip,
        funding_usd=funding_cost,
    )


def utc_from_ms(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc)

