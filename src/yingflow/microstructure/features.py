from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from statistics import mean
from typing import Any

from .orderbook import OrderBookSnapshot, estimate_impact_bps, orderbook_imbalance, spread_bps
from .trades import Trade, trade_imbalance


def _float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    return float(value)


def _int(value: Any, default: int = 0) -> int:
    if value is None or value == "":
        return default
    return int(value)


def _normalize_side(value: Any) -> str:
    side = str(value or "").strip().lower()
    if side == "buy":
        return "Buy"
    if side == "sell":
        return "Sell"
    raise ValueError("trade side must be 'Buy' or 'Sell'")


def coerce_trade(value: Trade | Mapping[str, Any]) -> Trade:
    if isinstance(value, Trade):
        return value
    if not isinstance(value, Mapping):
        raise TypeError("trade must be a Trade or mapping")
    return Trade(
        ts_ms=_int(
            value.get(
                "ts_ms",
                value.get("trade_ts_ms", value.get("time", value.get("timestamp_ms", 0))),
            )
        ),
        price=_float(value.get("price")),
        size=_float(value.get("size", value.get("qty", value.get("quantity", 0.0)))),
        side=_normalize_side(value.get("side")),
        exec_id=None if value.get("exec_id") is None else str(value.get("exec_id")),
        seq=None if value.get("seq") is None else _int(value.get("seq")),
    )


def _extract_levels(
    row: Mapping[str, Any],
    *,
    side_prefixes: Sequence[str],
    price_suffixes: Sequence[str],
    qty_suffixes: Sequence[str],
    levels: int,
) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for level in range(1, levels + 1):
        price = None
        qty = None
        for prefix in side_prefixes:
            for suffix in price_suffixes:
                key = f"{prefix}{suffix.format(level=level)}"
                if key in row:
                    price = row[key]
                    break
            if price is not None:
                break
        for prefix in side_prefixes:
            for suffix in qty_suffixes:
                key = f"{prefix}{suffix.format(level=level)}"
                if key in row:
                    qty = row[key]
                    break
            if qty is not None:
                break
        if price is None or qty is None:
            continue
        px = _float(price)
        sz = _float(qty)
        if px > 0 and sz > 0:
            out.append((px, sz))
    return out


def coerce_orderbook(
    value: OrderBookSnapshot | Mapping[str, Any],
    *,
    levels: int = 10,
) -> OrderBookSnapshot:
    if isinstance(value, OrderBookSnapshot):
        return value
    if not isinstance(value, Mapping):
        raise TypeError("orderbook must be an OrderBookSnapshot or mapping")

    if "bids" in value and "asks" in value:
        bids = [(float(p), float(q)) for p, q in value["bids"]]
        asks = [(float(p), float(q)) for p, q in value["asks"]]
        return OrderBookSnapshot(bids=bids, asks=asks)

    bids = _extract_levels(
        value,
        side_prefixes=("bid_", "bids_", "bid"),
        price_suffixes=("price_{level}", "px_{level}", "p{level}", "{level}_price", "{level}_px"),
        qty_suffixes=("size_{level}", "qty_{level}", "q{level}", "{level}_size", "{level}_qty"),
        levels=levels,
    )
    asks = _extract_levels(
        value,
        side_prefixes=("ask_", "asks_", "ask"),
        price_suffixes=("price_{level}", "px_{level}", "p{level}", "{level}_price", "{level}_px"),
        qty_suffixes=("size_{level}", "qty_{level}", "q{level}", "{level}_size", "{level}_qty"),
        levels=levels,
    )
    if not bids or not asks:
        raise ValueError("could not parse orderbook levels from mapping")
    return OrderBookSnapshot(bids=bids, asks=asks)


def spread_features(orderbook: OrderBookSnapshot | Mapping[str, Any]) -> dict[str, float]:
    ob = coerce_orderbook(orderbook)
    abs_spread = max(0.0, ob.best_ask - ob.best_bid)
    mid = ob.mid
    return {
        "mid_price": mid,
        "best_bid": ob.best_bid,
        "best_ask": ob.best_ask,
        "spread": abs_spread,
        "spread_bps": spread_bps(ob),
    }


def depth_features(
    orderbook: OrderBookSnapshot | Mapping[str, Any],
    *,
    levels: int = 5,
) -> dict[str, float]:
    ob = coerce_orderbook(orderbook, levels=levels)
    lv = max(1, int(levels))
    bid_levels = list(ob.bids)[:lv]
    ask_levels = list(ob.asks)[:lv]
    bid_depth = sum(q for _, q in bid_levels)
    ask_depth = sum(q for _, q in ask_levels)
    bid_notional = sum(p * q for p, q in bid_levels)
    ask_notional = sum(p * q for p, q in ask_levels)
    total_depth = bid_depth + ask_depth
    return {
        "bid_depth": bid_depth,
        "ask_depth": ask_depth,
        "total_depth": total_depth,
        "bid_depth_notional": bid_notional,
        "ask_depth_notional": ask_notional,
        "depth_imbalance": orderbook_imbalance(ob, levels=lv),
        "top_bid_size": bid_levels[0][1] if bid_levels else 0.0,
        "top_ask_size": ask_levels[0][1] if ask_levels else 0.0,
    }


def imbalance_features(
    *,
    orderbook: OrderBookSnapshot | Mapping[str, Any] | None = None,
    trades: Iterable[Trade | Mapping[str, Any]] | None = None,
    levels: int = 5,
) -> dict[str, float]:
    features: dict[str, float] = {}
    if orderbook is not None:
        ob = coerce_orderbook(orderbook, levels=levels)
        features["book_imbalance"] = orderbook_imbalance(ob, levels=levels)
    if trades is not None:
        normalized = [coerce_trade(t) for t in trades]
        trade_imb, buy_notional, sell_notional = trade_imbalance(normalized)
        signed_volume = sum(t.size * t.sign for t in normalized)
        features.update(
            {
                "trade_imbalance": trade_imb,
                "buy_notional": buy_notional,
                "sell_notional": sell_notional,
                "signed_volume": signed_volume,
            }
        )
    return features


def aggression_features(trades: Iterable[Trade | Mapping[str, Any]]) -> dict[str, float]:
    normalized = [coerce_trade(t) for t in trades]
    buy_count = sum(1 for t in normalized if t.sign > 0)
    sell_count = len(normalized) - buy_count
    buy_volume = sum(t.size for t in normalized if t.sign > 0)
    sell_volume = sum(t.size for t in normalized if t.sign < 0)
    net_count = buy_count - sell_count
    net_volume = buy_volume - sell_volume
    signed_notional = sum(t.notional * t.sign for t in normalized)
    total_count = len(normalized)
    total_volume = buy_volume + sell_volume
    total_notional = sum(t.notional for t in normalized)
    return {
        "trade_count": float(total_count),
        "buy_count": float(buy_count),
        "sell_count": float(sell_count),
        "buy_ratio": (buy_count / total_count) if total_count else 0.0,
        "buy_volume": buy_volume,
        "sell_volume": sell_volume,
        "net_count": float(net_count),
        "net_volume": net_volume,
        "signed_notional": signed_notional,
        "mean_trade_size": (total_volume / total_count) if total_count else 0.0,
        "mean_trade_notional": (total_notional / total_count) if total_count else 0.0,
    }


def impact_features(
    orderbook: OrderBookSnapshot | Mapping[str, Any],
    *,
    notionals_usd: Sequence[float] = (1_000.0, 5_000.0, 10_000.0),
) -> dict[str, float]:
    ob = coerce_orderbook(orderbook)
    features: dict[str, float] = {}
    for notional in notionals_usd:
        label = _format_notional_label(notional)
        buy_bps, buy_levels = estimate_impact_bps(ob, side="buy", notional_usd=float(notional))
        sell_bps, sell_levels = estimate_impact_bps(ob, side="sell", notional_usd=float(notional))
        features[f"impact_buy_{label}_bps"] = buy_bps
        features[f"impact_sell_{label}_bps"] = sell_bps
        features[f"impact_buy_{label}_levels"] = float(buy_levels)
        features[f"impact_sell_{label}_levels"] = float(sell_levels)
        features[f"impact_symmetry_{label}_bps"] = buy_bps - sell_bps
    return features


def tape_speed_features(trades: Iterable[Trade | Mapping[str, Any]]) -> dict[str, float]:
    normalized = sorted((coerce_trade(t) for t in trades), key=lambda t: (t.ts_ms, t.exec_id or ""))
    if not normalized:
        return {
            "duration_ms": 0.0,
            "trades_per_second": 0.0,
            "volume_per_second": 0.0,
            "notional_per_second": 0.0,
            "mean_interarrival_ms": 0.0,
            "min_interarrival_ms": 0.0,
            "max_interarrival_ms": 0.0,
        }

    start_ts = normalized[0].ts_ms
    end_ts = normalized[-1].ts_ms
    duration_ms = max(0, end_ts - start_ts)
    duration_s = max(duration_ms / 1000.0, 1e-9)
    volume = sum(t.size for t in normalized)
    notional = sum(t.notional for t in normalized)
    interarrivals = [cur.ts_ms - prev.ts_ms for prev, cur in zip(normalized, normalized[1:]) if cur.ts_ms >= prev.ts_ms]
    return {
        "duration_ms": float(duration_ms),
        "trades_per_second": len(normalized) / duration_s,
        "volume_per_second": volume / duration_s,
        "notional_per_second": notional / duration_s,
        "mean_interarrival_ms": mean(interarrivals) if interarrivals else 0.0,
        "min_interarrival_ms": min(interarrivals) if interarrivals else 0.0,
        "max_interarrival_ms": max(interarrivals) if interarrivals else 0.0,
    }


def window_summary_features(
    *,
    orderbook: OrderBookSnapshot | Mapping[str, Any] | None = None,
    trades: Iterable[Trade | Mapping[str, Any]] = (),
    levels: int = 5,
    notionals_usd: Sequence[float] = (1_000.0,),
) -> dict[str, float]:
    normalized_trades = [coerce_trade(t) for t in trades]
    features: dict[str, float] = {}
    if orderbook is not None:
        features.update(spread_features(orderbook))
        features.update(depth_features(orderbook, levels=levels))
        features.update(imbalance_features(orderbook=orderbook, levels=levels))
        features.update(impact_features(orderbook, notionals_usd=notionals_usd))
    if normalized_trades:
        features.update(imbalance_features(trades=normalized_trades))
        features.update(aggression_features(normalized_trades))
        features.update(tape_speed_features(normalized_trades))
        prices = [t.price for t in normalized_trades]
        sizes = [t.size for t in normalized_trades]
        notionals = [t.notional for t in normalized_trades]
        features.update(
            {
                "window_open_price": prices[0],
                "window_close_price": prices[-1],
                "window_high_price": max(prices),
                "window_low_price": min(prices),
                "window_return_bps": _return_bps(prices[0], prices[-1]),
                "window_vwap": (sum(notionals) / sum(sizes)) if sum(sizes) > 0 else 0.0,
                "window_total_volume": sum(sizes),
                "window_total_notional": sum(notionals),
            }
        )
    return features


def _return_bps(start_price: float, end_price: float) -> float:
    if start_price <= 0:
        return 0.0
    return (end_price - start_price) / start_price * 10_000.0


def _format_notional_label(notional_usd: float) -> str:
    value = float(notional_usd)
    if value.is_integer():
        return str(int(value))
    return str(value).replace(".", "_")
