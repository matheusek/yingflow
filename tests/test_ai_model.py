import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from yingflow.ai.dataset import build_feature_rows
from yingflow.ai.model import (
    FEATURE_COLUMNS,
    LinearSgdRegressor,
    evaluate_walk_forward_baseline,
    evaluate_walk_forward_trade_filter,
)
from yingflow.ai.walkforward import generate_walk_forward_splits
from yingflow.system.types import Candle


def _make_candles(n: int) -> list[Candle]:
    out = []
    ts = datetime(2026, 1, 1, tzinfo=timezone.utc)
    price = 100.0
    for i in range(n):
        step = 0.18 if (i // 10) % 2 == 0 else -0.12
        price += step
        out.append(
            Candle(
                ts=ts + timedelta(minutes=5 * i),
                o=price - 0.04,
                h=price + 0.22,
                l=price - 0.18,
                c=price,
                v=1000.0 + (i % 30) * 25.0,
                turnover=(1000.0 + (i % 30) * 25.0) * price,
            )
        )
    return out


class TestAiModel(unittest.TestCase):
    def test_linear_regressor_learns_signal(self):
        x_rows = [[0.0, 1.0], [1.0, 1.0], [2.0, 1.0], [3.0, 1.0]]
        y = [1.0, 3.0, 5.0, 7.0]
        model = LinearSgdRegressor(learning_rate=0.02, epochs=300, l2=0.0)
        model.fit(x_rows, y)
        pred = model.predict_one([4.0, 1.0])
        self.assertGreater(pred, 7.5)

    def test_feature_vector_width_is_stable(self):
        rows = build_feature_rows(_make_candles(140), horizon_bars=12)
        self.assertTrue(rows)
        self.assertEqual(len(FEATURE_COLUMNS), 59)

    def test_walk_forward_baseline_runs(self):
        rows = build_feature_rows(_make_candles(220), horizon_bars=12)
        splits = generate_walk_forward_splits(
            len(rows),
            train_size=80,
            test_size=24,
            step_size=24,
            embargo=4,
        )
        split_results, predictions, overall = evaluate_walk_forward_baseline(rows, splits)
        self.assertTrue(split_results)
        self.assertTrue(predictions)
        self.assertGreaterEqual(overall["trades"], 0.0)

    def test_trade_filter_runs(self):
        rows = build_feature_rows(_make_candles(220), horizon_bars=12)
        splits = generate_walk_forward_splits(
            len(rows),
            train_size=80,
            test_size=24,
            step_size=24,
            embargo=4,
        )
        split_results, predictions, overall = evaluate_walk_forward_trade_filter(rows, splits)
        self.assertTrue(split_results)
        self.assertTrue(predictions)
        self.assertGreaterEqual(overall["trades"], 0.0)


if __name__ == "__main__":
    unittest.main()
