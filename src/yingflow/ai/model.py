from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from statistics import mean
from typing import Dict, Iterable, List, Sequence, Tuple

from .dataset import FeatureRow
from .walkforward import WalkForwardSplit

FEATURE_COLUMNS: Tuple[str, ...] = (
    "ret_1_bps",
    "ret_3_bps",
    "ret_12_bps",
    "ret_24_bps",
    "range_12_bps",
    "range_24_bps",
    "atr_14_bps",
    "realized_vol_12_bps",
    "realized_vol_24_bps",
    "volume_ratio_12",
    "volume_ratio_48",
    "turnover_ratio_12",
    "turnover_ratio_48",
    "vwap_dist_12_bps",
    "vwap_dist_24_bps",
    "efficiency_12",
    "efficiency_24",
    "drift_12_bps",
    "drift_24_bps",
    "close_pos_1",
    "upper_wick_frac",
    "lower_wick_frac",
    "hour_sin",
    "hour_cos",
    "dow_sin",
    "dow_cos",
    "btc_ret_1_bps",
    "btc_ret_12_bps",
    "eth_ret_1_bps",
    "eth_ret_12_bps",
    "sol_vs_btc_ret_12_bps",
    "sol_vs_eth_ret_12_bps",
    "funding_rate_bps",
    "funding_rate_rolling_3_bps",
    "oi_level",
    "oi_delta_1_bps",
    "oi_delta_12_bps",
    "sm_bullish_sweep",
    "sm_bearish_sweep",
    "sm_displacement_up",
    "sm_displacement_down",
    "sm_bullish_fvg",
    "sm_bearish_fvg",
    "sm_bos_up",
    "sm_bos_down",
    "sm_choch_up",
    "sm_choch_down",
    "ms_has_window",
    "ms_book_imbalance",
    "ms_trade_imbalance",
    "ms_signed_notional",
    "ms_buy_ratio",
    "ms_spread_bps",
    "ms_impact_buy_2000_bps",
    "ms_impact_sell_2000_bps",
    "ms_depth_levels_used_2k",
    "ms_trades_per_second",
    "ms_volume_per_second",
    "ms_notional_per_second",
)


@dataclass(frozen=True)
class BaselinePrediction:
    ts: str
    predicted_side: str
    predicted_long_bps: float
    predicted_short_bps: float
    realized_bps: float


@dataclass(frozen=True)
class TradeFilterPrediction:
    ts: str
    predicted_trade: int
    predicted_side: str
    predicted_opportunity_bps: float
    predicted_long_bps: float
    predicted_short_bps: float
    realized_bps: float


@dataclass(frozen=True)
class BaselineSplitResult:
    split_index: int
    threshold_bps: float
    train_rows: int
    test_rows: int
    trades: int
    long_trades: int
    short_trades: int
    total_realized_bps: float
    avg_realized_bps: float
    win_rate: float


@dataclass(frozen=True)
class TradeFilterSplitResult:
    split_index: int
    opportunity_threshold_bps: float
    train_rows: int
    test_rows: int
    predicted_trades: int
    long_trades: int
    short_trades: int
    total_realized_bps: float
    avg_realized_bps: float
    win_rate: float


class LinearSgdRegressor:
    def __init__(
        self,
        *,
        learning_rate: float = 0.001,
        epochs: int = 40,
        l2: float = 0.0001,
        max_abs_err: float = 250.0,
    ) -> None:
        self.learning_rate = float(learning_rate)
        self.epochs = int(epochs)
        self.l2 = float(l2)
        self.max_abs_err = float(max_abs_err)
        self.weights: List[float] = []
        self.bias: float = 0.0
        self.means: List[float] = []
        self.scales: List[float] = []

    def fit(self, x_rows: Sequence[Sequence[float]], y: Sequence[float]) -> None:
        if not x_rows or len(x_rows) != len(y):
            raise ValueError("x_rows and y must be non-empty and aligned.")
        n_features = len(x_rows[0])
        self.means = []
        self.scales = []
        for j in range(n_features):
            col = [float(row[j]) for row in x_rows]
            mu = mean(col)
            variance = sum((v - mu) ** 2 for v in col) / len(col)
            scale = math.sqrt(variance) if variance > 1e-12 else 1.0
            self.means.append(mu)
            self.scales.append(scale)

        norm_x = [self._normalize_row(row) for row in x_rows]
        self.weights = [0.0] * n_features
        self.bias = mean(float(v) for v in y)

        for _ in range(self.epochs):
            for row, target in zip(norm_x, y):
                pred = self.bias + sum(w * x for w, x in zip(self.weights, row))
                err = _clip(pred - float(target), self.max_abs_err)
                self.bias -= self.learning_rate * err
                for j in range(n_features):
                    grad = (err * row[j]) + (self.l2 * self.weights[j])
                    self.weights[j] -= self.learning_rate * grad

    def predict_one(self, row: Sequence[float]) -> float:
        norm = self._normalize_row(row)
        return self.bias + sum(w * x for w, x in zip(self.weights, norm))

    def _normalize_row(self, row: Sequence[float]) -> List[float]:
        return [(float(v) - mu) / scale for v, mu, scale in zip(row, self.means, self.scales)]


def evaluate_walk_forward_baseline(
    rows: Sequence[FeatureRow],
    splits: Sequence[WalkForwardSplit],
) -> Tuple[List[BaselineSplitResult], List[BaselinePrediction], Dict[str, float]]:
    split_results: List[BaselineSplitResult] = []
    predictions: List[BaselinePrediction] = []

    for split_index, split in enumerate(splits, start=1):
        train_rows = rows[split.train_start : split.train_end]
        test_rows = rows[split.test_start : split.test_end]
        if not train_rows or not test_rows:
            continue

        x_train = [_feature_vector(row) for row in train_rows]
        y_long_train = [row.long_ret_12_net_bps for row in train_rows]
        y_short_train = [row.short_ret_12_net_bps for row in train_rows]

        long_model = LinearSgdRegressor()
        short_model = LinearSgdRegressor()
        long_model.fit(x_train, y_long_train)
        short_model.fit(x_train, y_short_train)

        train_preds = [
            _predict_row(row, long_model=long_model, short_model=short_model) for row in train_rows
        ]
        threshold_bps = _select_threshold(train_rows, train_preds)

        test_predictions = []
        for row in test_rows:
            pred_side, pred_long, pred_short = _predict_row(
                row,
                long_model=long_model,
                short_model=short_model,
                threshold_bps=threshold_bps,
            )
            realized = _realized_bps(row, pred_side)
            pred = BaselinePrediction(
                ts=row.ts,
                predicted_side=pred_side,
                predicted_long_bps=pred_long,
                predicted_short_bps=pred_short,
                realized_bps=realized,
            )
            predictions.append(pred)
            test_predictions.append(pred)

        split_results.append(_summarize_split(split_index, threshold_bps, train_rows, test_predictions))

    overall = _summarize_overall(split_results)
    return split_results, predictions, overall


def write_predictions_csv(predictions: Sequence[BaselinePrediction], path: str) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "ts",
                "predicted_side",
                "predicted_long_bps",
                "predicted_short_bps",
                "realized_bps",
            ],
        )
        w.writeheader()
        for row in predictions:
            w.writerow(
                {
                    "ts": row.ts,
                    "predicted_side": row.predicted_side,
                    "predicted_long_bps": f"{row.predicted_long_bps:.8f}",
                    "predicted_short_bps": f"{row.predicted_short_bps:.8f}",
                    "realized_bps": f"{row.realized_bps:.8f}",
                }
            )


def write_trade_filter_predictions_csv(predictions: Sequence[TradeFilterPrediction], path: str) -> None:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "ts",
                "predicted_trade",
                "predicted_side",
                "predicted_opportunity_bps",
                "predicted_long_bps",
                "predicted_short_bps",
                "realized_bps",
            ],
        )
        w.writeheader()
        for row in predictions:
            w.writerow(
                {
                    "ts": row.ts,
                    "predicted_trade": row.predicted_trade,
                    "predicted_side": row.predicted_side,
                    "predicted_opportunity_bps": f"{row.predicted_opportunity_bps:.8f}",
                    "predicted_long_bps": f"{row.predicted_long_bps:.8f}",
                    "predicted_short_bps": f"{row.predicted_short_bps:.8f}",
                    "realized_bps": f"{row.realized_bps:.8f}",
                }
            )


def evaluate_walk_forward_trade_filter(
    rows: Sequence[FeatureRow],
    splits: Sequence[WalkForwardSplit],
) -> Tuple[List[TradeFilterSplitResult], List[TradeFilterPrediction], Dict[str, float]]:
    split_results: List[TradeFilterSplitResult] = []
    predictions: List[TradeFilterPrediction] = []

    for split_index, split in enumerate(splits, start=1):
        train_rows = rows[split.train_start : split.train_end]
        test_rows = rows[split.test_start : split.test_end]
        if not train_rows or not test_rows:
            continue

        x_train = [_feature_vector(row) for row in train_rows]
        y_long_train = [row.long_ret_12_net_bps for row in train_rows]
        y_short_train = [row.short_ret_12_net_bps for row in train_rows]
        y_opp_train = [_opportunity_target(row) for row in train_rows]

        long_model = LinearSgdRegressor()
        short_model = LinearSgdRegressor()
        opp_model = LinearSgdRegressor()
        long_model.fit(x_train, y_long_train)
        short_model.fit(x_train, y_short_train)
        opp_model.fit(x_train, y_opp_train)

        train_preds = [
            _predict_trade_filter_row(row, long_model=long_model, short_model=short_model, opp_model=opp_model)
            for row in train_rows
        ]
        threshold_bps = _select_opportunity_threshold(train_rows, train_preds)

        split_predictions: List[TradeFilterPrediction] = []
        for row in test_rows:
            predicted_trade, side, opp_bps, pred_long, pred_short = _predict_trade_filter_row(
                row,
                long_model=long_model,
                short_model=short_model,
                opp_model=opp_model,
                opportunity_threshold_bps=threshold_bps,
            )
            realized = _realized_bps(row, side if predicted_trade else "flat")
            pred = TradeFilterPrediction(
                ts=row.ts,
                predicted_trade=predicted_trade,
                predicted_side=side,
                predicted_opportunity_bps=opp_bps,
                predicted_long_bps=pred_long,
                predicted_short_bps=pred_short,
                realized_bps=realized,
            )
            predictions.append(pred)
            split_predictions.append(pred)

        split_results.append(
            _summarize_trade_filter_split(split_index, threshold_bps, train_rows, split_predictions)
        )

    overall = _summarize_trade_filter_overall(split_results)
    return split_results, predictions, overall


def _feature_vector(row: FeatureRow) -> List[float]:
    return [float(getattr(row, name)) for name in FEATURE_COLUMNS]


def _predict_row(
    row: FeatureRow,
    *,
    long_model: LinearSgdRegressor,
    short_model: LinearSgdRegressor,
    threshold_bps: float = 0.0,
) -> Tuple[str, float, float]:
    vector = _feature_vector(row)
    pred_long = long_model.predict_one(vector)
    pred_short = short_model.predict_one(vector)

    best_pred = max(pred_long, pred_short)
    if best_pred <= threshold_bps:
        return "flat", pred_long, pred_short
    if pred_long >= pred_short:
        return "long", pred_long, pred_short
    return "short", pred_long, pred_short


def _predict_trade_filter_row(
    row: FeatureRow,
    *,
    long_model: LinearSgdRegressor,
    short_model: LinearSgdRegressor,
    opp_model: LinearSgdRegressor,
    opportunity_threshold_bps: float = 0.0,
) -> Tuple[int, str, float, float, float]:
    vector = _feature_vector(row)
    pred_long = long_model.predict_one(vector)
    pred_short = short_model.predict_one(vector)
    pred_opp = opp_model.predict_one(vector)
    if pred_opp <= opportunity_threshold_bps:
        return 0, "flat", pred_opp, pred_long, pred_short
    side = "long" if pred_long >= pred_short else "short"
    return 1, side, pred_opp, pred_long, pred_short


def _select_threshold(
    rows: Sequence[FeatureRow],
    train_preds: Sequence[Tuple[str, float, float]],
) -> float:
    candidate_thresholds = [0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
    best_threshold = 0.0
    best_score = float("-inf")
    min_trades = max(20, len(rows) // 20)

    for threshold in candidate_thresholds:
        pnl = 0.0
        trades = 0
        for row, (_, pred_long, pred_short) in zip(rows, train_preds):
            side = "flat"
            best_pred = max(pred_long, pred_short)
            if best_pred > threshold:
                side = "long" if pred_long >= pred_short else "short"
            if side == "flat":
                continue
            trades += 1
            pnl += _realized_bps(row, side)
        if trades < min_trades:
            continue
        score = pnl / trades
        if score > best_score:
            best_score = score
            best_threshold = threshold
    return best_threshold


def _select_opportunity_threshold(
    rows: Sequence[FeatureRow],
    train_preds: Sequence[Tuple[int, str, float, float, float]],
) -> float:
    candidate_thresholds = [0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0]
    best_threshold = 0.0
    best_score = float("-inf")
    min_trades = max(15, len(rows) // 30)

    for threshold in candidate_thresholds:
        pnl = 0.0
        trades = 0
        for row, (_, side, pred_opp, _, _) in zip(rows, train_preds):
            if pred_opp <= threshold or side == "flat":
                continue
            trades += 1
            pnl += _realized_bps(row, side)
        if trades < min_trades:
            continue
        score = pnl / trades
        if score > best_score:
            best_score = score
            best_threshold = threshold
    return best_threshold


def _realized_bps(row: FeatureRow, side: str) -> float:
    if side == "long":
        return row.long_ret_12_net_bps
    if side == "short":
        return row.short_ret_12_net_bps
    return 0.0


def _summarize_split(
    split_index: int,
    threshold_bps: float,
    train_rows: Sequence[FeatureRow],
    test_predictions: Sequence[BaselinePrediction],
) -> BaselineSplitResult:
    trades = [p for p in test_predictions if p.predicted_side != "flat"]
    long_trades = sum(1 for p in trades if p.predicted_side == "long")
    short_trades = sum(1 for p in trades if p.predicted_side == "short")
    total_realized = sum(p.realized_bps for p in trades)
    avg_realized = (total_realized / len(trades)) if trades else 0.0
    wins = sum(1 for p in trades if p.realized_bps > 0)
    win_rate = (wins / len(trades)) if trades else 0.0
    return BaselineSplitResult(
        split_index=split_index,
        threshold_bps=threshold_bps,
        train_rows=len(train_rows),
        test_rows=len(test_predictions),
        trades=len(trades),
        long_trades=long_trades,
        short_trades=short_trades,
        total_realized_bps=total_realized,
        avg_realized_bps=avg_realized,
        win_rate=win_rate,
    )


def _summarize_overall(split_results: Iterable[BaselineSplitResult]) -> Dict[str, float]:
    split_results = list(split_results)
    total_trades = sum(r.trades for r in split_results)
    total_realized = sum(r.total_realized_bps for r in split_results)
    avg_realized = (total_realized / total_trades) if total_trades else 0.0
    total_longs = sum(r.long_trades for r in split_results)
    total_shorts = sum(r.short_trades for r in split_results)
    weighted_wins = sum(r.win_rate * r.trades for r in split_results)
    return {
        "splits": float(len(split_results)),
        "trades": float(total_trades),
        "long_trades": float(total_longs),
        "short_trades": float(total_shorts),
        "total_realized_bps": total_realized,
        "avg_realized_bps": avg_realized,
        "win_rate": (weighted_wins / total_trades) if total_trades else 0.0,
    }


def _summarize_trade_filter_split(
    split_index: int,
    threshold_bps: float,
    train_rows: Sequence[FeatureRow],
    predictions: Sequence[TradeFilterPrediction],
) -> TradeFilterSplitResult:
    trades = [p for p in predictions if p.predicted_trade == 1 and p.predicted_side != "flat"]
    long_trades = sum(1 for p in trades if p.predicted_side == "long")
    short_trades = sum(1 for p in trades if p.predicted_side == "short")
    total_realized = sum(p.realized_bps for p in trades)
    avg_realized = (total_realized / len(trades)) if trades else 0.0
    wins = sum(1 for p in trades if p.realized_bps > 0)
    win_rate = (wins / len(trades)) if trades else 0.0
    return TradeFilterSplitResult(
        split_index=split_index,
        opportunity_threshold_bps=threshold_bps,
        train_rows=len(train_rows),
        test_rows=len(predictions),
        predicted_trades=len(trades),
        long_trades=long_trades,
        short_trades=short_trades,
        total_realized_bps=total_realized,
        avg_realized_bps=avg_realized,
        win_rate=win_rate,
    )


def _summarize_trade_filter_overall(
    split_results: Iterable[TradeFilterSplitResult],
) -> Dict[str, float]:
    split_results = list(split_results)
    total_trades = sum(r.predicted_trades for r in split_results)
    total_realized = sum(r.total_realized_bps for r in split_results)
    avg_realized = (total_realized / total_trades) if total_trades else 0.0
    total_longs = sum(r.long_trades for r in split_results)
    total_shorts = sum(r.short_trades for r in split_results)
    weighted_wins = sum(r.win_rate * r.predicted_trades for r in split_results)
    return {
        "splits": float(len(split_results)),
        "trades": float(total_trades),
        "long_trades": float(total_longs),
        "short_trades": float(total_shorts),
        "total_realized_bps": total_realized,
        "avg_realized_bps": avg_realized,
        "win_rate": (weighted_wins / total_trades) if total_trades else 0.0,
    }


def _opportunity_target(row: FeatureRow) -> float:
    return max(0.0, row.long_ret_12_net_bps, row.short_ret_12_net_bps)


def _clip(value: float, max_abs: float) -> float:
    if value > max_abs:
        return max_abs
    if value < -max_abs:
        return -max_abs
    return value
