import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.smart_money.features import (
    SmartMoneyState,
    bos_choch_features,
    confirmed_swing_points,
    displacement_features,
    fair_value_gap_features,
    liquidity_sweep_features,
    smart_money_summary,
)
from yingflow.system.types import Candle


def _c(ts_i: int, o: float, h: float, l: float, c: float) -> Candle:
    return Candle(
        ts=datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=5 * ts_i),
        o=o,
        h=h,
        l=l,
        c=c,
        v=1000.0,
        turnover=1000.0 * c,
    )


class TestSmartMoneyFeatures(unittest.TestCase):
    def test_confirmed_swings(self):
        candles = [
            _c(0, 100, 101, 99, 100),
            _c(1, 100, 103, 99.5, 102),
            _c(2, 102, 105, 101, 104),
            _c(3, 104, 103, 100, 101),
            _c(4, 101, 102, 98, 99),
            _c(5, 99, 101, 98.5, 100),
        ]
        swings = confirmed_swing_points(candles, left=1, right=1)
        self.assertTrue(any(s.kind == "high" and s.index == 2 for s in swings))
        self.assertTrue(any(s.kind == "low" and s.index == 4 for s in swings))

    def test_liquidity_sweep_and_fvg(self):
        candles = [
            _c(0, 100, 101, 99, 100),
            _c(1, 100, 102, 99.5, 101),
            _c(2, 101, 103, 100, 102),
            _c(3, 102, 104, 101, 103),
            _c(4, 103, 106, 102, 102.5),
        ]
        sweep = liquidity_sweep_features(candles, i=4, lookback=4, min_sweep_bps=1.0)
        self.assertEqual(sweep["bearish_sweep"], 1.0)

        candles_fvg = [
            _c(0, 100, 101, 99, 100),
            _c(1, 100, 103, 100, 102),
            _c(2, 104, 106, 104, 105),
        ]
        fvg = fair_value_gap_features(candles_fvg, i=2, min_gap_bps=1.0)
        self.assertEqual(fvg["bullish_fvg"], 1.0)

    def test_displacement_and_bos_choch(self):
        candles = []
        price = 100.0
        for i in range(20):
            candles.append(_c(i, price, price + 0.8, price - 0.8, price + 0.1))
            price += 0.1
        candles.append(_c(20, 102.0, 105.5, 101.9, 105.2))
        disp = displacement_features(candles, i=20)
        self.assertEqual(disp["displacement_up"], 1.0)

        state = SmartMoneyState(last_swing_high=104.0, last_swing_low=99.0, last_break_direction=-1)
        bos, new_state = bos_choch_features(candles, i=20, state=state)
        self.assertEqual(bos["bos_up"], 1.0)
        self.assertEqual(bos["choch_up"], 1.0)
        self.assertEqual(new_state.last_break_direction, 1)

    def test_summary_runs(self):
        candles = [_c(i, 100 + i, 101 + i, 99 + i, 100.5 + i) for i in range(30)]
        summary = smart_money_summary(candles)
        self.assertIn("swing_points", summary)
        self.assertIn("bullish_sweeps", summary)


if __name__ == "__main__":
    unittest.main()
