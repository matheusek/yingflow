import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.microstructure.features import (
    aggression_features,
    coerce_orderbook,
    coerce_trade,
    depth_features,
    impact_features,
    imbalance_features,
    spread_features,
    tape_speed_features,
    window_summary_features,
)
from yingflow.microstructure.orderbook import OrderBookSnapshot
from yingflow.microstructure.trades import Trade


class TestMicrostructureFeatures(unittest.TestCase):
    def test_coercion_from_row_mappings(self):
        trade = coerce_trade({"time": "1000", "price": "100.5", "size": "2.0", "side": "buy"})
        self.assertEqual(trade.ts_ms, 1000)
        self.assertEqual(trade.side, "Buy")

        ob = coerce_orderbook(
            {
                "bid_price_1": "99.0",
                "bid_size_1": "5.0",
                "bid_price_2": "98.5",
                "bid_size_2": "4.0",
                "ask_price_1": "101.0",
                "ask_size_1": "6.0",
                "ask_price_2": "101.5",
                "ask_size_2": "3.0",
            }
        )
        self.assertEqual(ob.best_bid, 99.0)
        self.assertEqual(ob.best_ask, 101.0)

    def test_spread_depth_and_imbalance_features(self):
        ob = OrderBookSnapshot(
            bids=[(99.0, 10.0), (98.0, 5.0)],
            asks=[(101.0, 8.0), (102.0, 7.0)],
        )
        spread = spread_features(ob)
        depth = depth_features(ob, levels=2)
        imbalance = imbalance_features(orderbook=ob, levels=2)

        self.assertAlmostEqual(spread["mid_price"], 100.0, places=8)
        self.assertAlmostEqual(spread["spread_bps"], 200.0, places=8)
        self.assertAlmostEqual(depth["bid_depth"], 15.0, places=8)
        self.assertAlmostEqual(depth["ask_depth"], 15.0, places=8)
        self.assertAlmostEqual(depth["depth_imbalance"], 0.0, places=8)
        self.assertAlmostEqual(imbalance["book_imbalance"], 0.0, places=8)

    def test_aggression_and_tape_speed_features(self):
        trades = [
            Trade(ts_ms=1_000, price=100.0, size=2.0, side="Buy"),
            Trade(ts_ms=1_300, price=101.0, size=1.0, side="Sell"),
            Trade(ts_ms=1_900, price=102.0, size=3.0, side="Buy"),
        ]
        aggression = aggression_features(trades)
        speed = tape_speed_features(trades)
        imbalance = imbalance_features(trades=trades)

        self.assertEqual(aggression["trade_count"], 3.0)
        self.assertAlmostEqual(aggression["buy_ratio"], 2.0 / 3.0, places=8)
        self.assertAlmostEqual(aggression["net_volume"], 4.0, places=8)
        self.assertAlmostEqual(aggression["signed_notional"], 405.0, places=8)
        self.assertAlmostEqual(speed["duration_ms"], 900.0, places=8)
        self.assertAlmostEqual(speed["trades_per_second"], 3.0 / 0.9, places=8)
        self.assertAlmostEqual(speed["mean_interarrival_ms"], 450.0, places=8)
        self.assertAlmostEqual(imbalance["signed_volume"], 4.0, places=8)

    def test_impact_and_window_summary_features(self):
        ob = OrderBookSnapshot(
            bids=[(99.0, 10.0), (98.0, 10.0)],
            asks=[(101.0, 10.0), (102.0, 10.0)],
        )
        trades = [
            Trade(ts_ms=1_000, price=100.0, size=2.0, side="Buy"),
            Trade(ts_ms=1_500, price=101.0, size=1.0, side="Sell"),
            Trade(ts_ms=2_000, price=102.0, size=3.0, side="Buy"),
        ]

        impact = impact_features(ob, notionals_usd=(1_000.0,))
        summary = window_summary_features(orderbook=ob, trades=trades, levels=2, notionals_usd=(1_000.0,))

        self.assertAlmostEqual(impact["impact_buy_1000_bps"], 100.0, places=8)
        self.assertAlmostEqual(impact["impact_sell_1000_bps"], 100.0, places=8)
        self.assertEqual(impact["impact_buy_1000_levels"], 1.0)
        self.assertAlmostEqual(summary["window_return_bps"], 200.0, places=8)
        self.assertAlmostEqual(summary["window_total_volume"], 6.0, places=8)
        self.assertAlmostEqual(summary["window_vwap"], 607.0 / 6.0, places=8)
        self.assertIn("spread_bps", summary)
        self.assertIn("trades_per_second", summary)


if __name__ == "__main__":
    unittest.main()
