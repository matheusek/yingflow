import os
import sys
import unittest
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.costs.model import FundingPayment, Side, SlippageModel, estimate_round_trip_costs


class TestCostsModel(unittest.TestCase):
    def test_round_trip_fee_and_slippage(self):
        costs = estimate_round_trip_costs(
            side=Side.LONG,
            entry_notional_usd=10_000.0,
            exit_notional_usd=10_000.0,
            entry_fee_rate=0.00055,
            exit_fee_rate=0.00055,
            entry_spread_bps=2.0,  # half-spread per side = 1 bps
            exit_spread_bps=2.0,
            slippage=SlippageModel(bps_per_side=0.0, include_half_spread=True),
            funding_events=(),
        )
        self.assertAlmostEqual(costs.entry_fee_usd, 5.5, places=8)
        self.assertAlmostEqual(costs.exit_fee_usd, 5.5, places=8)
        self.assertAlmostEqual(costs.entry_slippage_usd, 1.0, places=8)
        self.assertAlmostEqual(costs.exit_slippage_usd, 1.0, places=8)
        self.assertAlmostEqual(costs.funding_usd, 0.0, places=8)
        self.assertAlmostEqual(costs.total_usd, 13.0, places=8)

    def test_funding_sign_convention(self):
        t = datetime(2026, 4, 23, 0, 0, tzinfo=timezone.utc)
        ev = [FundingPayment(timestamp=t, funding_rate=0.0001)]  # +1 bp

        long_cost = estimate_round_trip_costs(
            side=Side.LONG,
            entry_notional_usd=10_000.0,
            exit_notional_usd=10_000.0,
            entry_fee_rate=0.0,
            exit_fee_rate=0.0,
            entry_spread_bps=None,
            exit_spread_bps=None,
            slippage=SlippageModel(bps_per_side=0.0, include_half_spread=False),
            funding_events=ev,
        ).funding_usd
        short_cost = estimate_round_trip_costs(
            side=Side.SHORT,
            entry_notional_usd=10_000.0,
            exit_notional_usd=10_000.0,
            entry_fee_rate=0.0,
            exit_fee_rate=0.0,
            entry_spread_bps=None,
            exit_spread_bps=None,
            slippage=SlippageModel(bps_per_side=0.0, include_half_spread=False),
            funding_events=ev,
        ).funding_usd

        # Positive funding means longs pay.
        self.assertAlmostEqual(long_cost, 1.0, places=8)
        self.assertAlmostEqual(short_cost, -1.0, places=8)


if __name__ == "__main__":
    unittest.main()
