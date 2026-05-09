"""
Bybit fee schedules vary by VIP tier and product.

Keep defaults explicit and configurable; do not assume these are correct for every account.
"""

from __future__ import annotations

from yingflow.costs import FeeSchedule


# Reference "non-VIP" style defaults often used for USDT linear perpetuals.
# Verify on your Bybit account / fee page before using in live simulation.
BYBIT_USDT_PERP_REFERENCE = FeeSchedule(maker=0.0002, taker=0.00055)

