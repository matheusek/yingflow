import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.microstructure.orderbook import (
    OrderBookSnapshot,
    estimate_impact_bps,
    orderbook_imbalance,
    spread_bps,
)


class TestOrderBookMicrostructure(unittest.TestCase):
    def test_spread_bps(self):
        ob = OrderBookSnapshot(bids=[(99.0, 10.0)], asks=[(101.0, 10.0)])
        self.assertAlmostEqual(spread_bps(ob), (2.0 / 100.0) * 10_000.0, places=8)

    def test_imbalance(self):
        ob = OrderBookSnapshot(
            bids=[(99.0, 10.0), (98.0, 10.0)],
            asks=[(101.0, 5.0), (102.0, 5.0)],
        )
        # bids sum=20, asks sum=10 => (20-10)/30 = 1/3
        self.assertAlmostEqual(orderbook_imbalance(ob, levels=2), 1.0 / 3.0, places=8)

    def test_impact_buy_sell(self):
        ob = OrderBookSnapshot(
            bids=[(99.0, 10.0), (98.0, 10.0)],
            asks=[(101.0, 10.0), (102.0, 10.0)],
        )
        # mid=100; notional 1000 => qty=10
        buy_bps, buy_lv = estimate_impact_bps(ob, side="buy", notional_usd=1000.0)
        sell_bps, sell_lv = estimate_impact_bps(ob, side="sell", notional_usd=1000.0)
        # buy vwap hits 101, slip=(101-100)/100=1% => 100 bps
        self.assertAlmostEqual(buy_bps, 100.0, places=8)
        self.assertEqual(buy_lv, 1)
        # sell vwap hits 99, slip=(100-99)/100=1% => 100 bps
        self.assertAlmostEqual(sell_bps, 100.0, places=8)
        self.assertEqual(sell_lv, 1)


if __name__ == "__main__":
    unittest.main()
