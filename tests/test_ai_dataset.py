import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai import build_feature_rows, generate_walk_forward_splits
from yingflow.system.types import Candle


def _make_candles(n: int) -> list[Candle]:
    out = []
    ts = datetime(2026, 1, 1, tzinfo=timezone.utc)
    price = 100.0
    for i in range(n):
        price += 0.12 if i % 3 != 0 else -0.04
        out.append(
            Candle(
                ts=ts + timedelta(minutes=5 * i),
                o=price - 0.05,
                h=price + 0.20,
                l=price - 0.20,
                c=price,
                v=1000.0 + i,
                turnover=(1000.0 + i) * price,
            )
        )
    return out


class TestAiDataset(unittest.TestCase):
    def test_build_feature_rows(self):
        rows = build_feature_rows(_make_candles(120), horizon_bars=12)
        self.assertTrue(rows)
        row = rows[0]
        self.assertIn(row.best_side_12, {"long", "short", "flat"})
        self.assertIn(row.triple_barrier_long_12, {-1, 0, 1})
        self.assertAlmostEqual(abs((row.hour_sin**2 + row.hour_cos**2) - 1.0), 0.0, places=6)

    def test_walk_forward_splits(self):
        splits = generate_walk_forward_splits(
            100,
            train_size=40,
            test_size=10,
            step_size=10,
            embargo=5,
        )
        self.assertEqual(len(splits), 5)
        self.assertEqual(splits[0].train_start, 0)
        self.assertEqual(splits[0].train_end, 40)
        self.assertEqual(splits[0].test_start, 45)
        self.assertEqual(splits[0].test_end, 55)

    def test_build_feature_rows_with_context(self):
        candles = _make_candles(120)
        funding_by_ts = {candles[60].ts.isoformat(): 0.0001}
        oi_by_ts = {c.ts.isoformat(): 100000.0 + i * 100.0 for i, c in enumerate(candles)}
        rows = build_feature_rows(
            candles,
            horizon_bars=12,
            btc_candles=candles,
            eth_candles=candles,
            funding_by_ts=funding_by_ts,
            open_interest_by_ts=oi_by_ts,
        )
        self.assertTrue(rows)
        row = rows[20]
        self.assertAlmostEqual(row.sol_vs_btc_ret_12_bps, 0.0, places=6)
        self.assertGreaterEqual(row.oi_level, 100000.0)
        self.assertGreaterEqual(row.sm_bullish_sweep, 0.0)
        self.assertEqual(row.ms_has_window, 0.0)


if __name__ == "__main__":
    unittest.main()
